from datetime import timedelta
from decimal import Decimal

from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User
from .models import Application, Notification, Scholarship


def _current_student(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return None

    try:
        return User.objects.get(id=user_id, role="student")
    except User.DoesNotExist:
        return None


def _student_cgpa(student):
    return student.cgpa if student.cgpa is not None else Decimal("0.00")


def _deadline_scholarships(student):
    today = timezone.localdate()
    return Scholarship.objects.filter(
        is_active=True,
        minimum_cgpa__lte=_student_cgpa(student),
        deadline__gte=today,
        deadline__lte=today + timedelta(days=7),
    )


def student_dashboard(request):
    student = _current_student(request)
    if not student:
        messages.error(request, "Please log in as a student to continue.")
        return redirect("login")

    eligible_scholarships = Scholarship.objects.filter(
        is_active=True,
        minimum_cgpa__lte=_student_cgpa(student),
    )
    application_counts = Application.objects.filter(student=student).values("status").annotate(total=Count("id"))
    status_totals = {item["status"]: item["total"] for item in application_counts}

    context = {
        "student": student,
        "eligible_count": eligible_scholarships.count(),
        "applications_count": Application.objects.filter(student=student).count(),
        "approved_count": status_totals.get(Application.STATUS_APPROVED, 0),
        "deadline_count": _deadline_scholarships(student).count(),
        "recent_applications": Application.objects.filter(student=student).select_related("scholarship")[:3],
        "recent_notifications": Notification.objects.filter(student=student)[:3],
    }
    return render(request, 'student_dashboard/student_dashboard.html', context)


def scholarships(request):
    student = _current_student(request)
    if not student:
        messages.error(request, "Please log in as a student to continue.")
        return redirect("login")

    cgpa = _student_cgpa(student)

    if request.method == "POST":
        scholarship = get_object_or_404(
            Scholarship,
            id=request.POST.get("scholarship_id"),
            is_active=True,
            minimum_cgpa__lte=cgpa,
        )
        application, created = Application.objects.get_or_create(
            student=student,
            scholarship=scholarship,
        )

        if created:
            Notification.objects.create(
                student=student,
                title="Application submitted",
                message=f"Your application for {scholarship.title} was submitted successfully.",
                notification_type=Notification.TYPE_STATUS,
            )
            messages.success(request, "Application submitted successfully.")
        else:
            messages.info(request, "You already applied for this scholarship.")

        return redirect("scholarships")

    eligible_scholarships = Scholarship.objects.filter(is_active=True, minimum_cgpa__lte=cgpa)
    locked_scholarships = Scholarship.objects.filter(is_active=True, minimum_cgpa__gt=cgpa)
    applied_ids = set(
        Application.objects.filter(student=student).values_list("scholarship_id", flat=True)
    )

    context = {
        "student": student,
        "eligible_scholarships": eligible_scholarships,
        "locked_scholarships": locked_scholarships,
        "applied_ids": applied_ids,
    }
    return render(request, 'student_dashboard/scholarships.html', context)


def applications(request):
    student = _current_student(request)
    if not student:
        messages.error(request, "Please log in as a student to continue.")
        return redirect("login")

    context = {
        "student": student,
        "applications": Application.objects.filter(student=student).select_related("scholarship"),
    }
    return render(request, 'student_dashboard/applications.html', context)


def notifications(request):
    student = _current_student(request)
    if not student:
        messages.error(request, "Please log in as a student to continue.")
        return redirect("login")

    context = {
        "student": student,
        "notifications": Notification.objects.filter(student=student),
        "deadline_scholarships": _deadline_scholarships(student),
    }
    return render(request, 'student_dashboard/notifications.html', context)
