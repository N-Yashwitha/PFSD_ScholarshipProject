from datetime import date
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User
from studentapp.models import Application, Notification, Scholarship


def _current_admin(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return None

    try:
        return User.objects.get(id=user_id, role="admin")
    except User.DoesNotExist:
        return None
def manage_applications(request):
    admin_user = _current_admin(request)
    if not admin_user:
        messages.error(request, "Login as admin")
        return redirect("login")

    if request.method == "POST":
        application = get_object_or_404(Application, id=request.POST.get("application_id"))

        application.status = request.POST.get("status")
        application.comments = request.POST.get("comments")
        application.save()

        # 🔔 send notification
        Notification.objects.create(
            student=application.student,
            title="Application Updated",
            message=f"Your application for {application.scholarship.title} is {application.get_status_display()}",
            notification_type=Notification.TYPE_STATUS,
        )

        messages.success(request, "Application updated")
        return redirect("manage_applications")

    applications = Application.objects.select_related("student", "scholarship")

    return render(request, "adminapp/manage_applications.html", {
        "applications": applications
    })

def _decimal_field(value, field_name, maximum=None):
    try:
        amount = Decimal(value or "0").quantize(Decimal("0.01"))
    except InvalidOperation:
        raise ValueError(f"Enter a valid {field_name}.")

    if amount < Decimal("0"):
        raise ValueError(f"{field_name.title()} cannot be negative.")

    if maximum is not None and amount > maximum:
        raise ValueError(f"{field_name.title()} cannot be greater than {maximum}.")

    return amount


def admin_dashboard(request):
    admin_user = _current_admin(request)
    if not admin_user:
        messages.error(request, "Please log in as an admin to continue.")
        return redirect("login")

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_scholarship":
            try:
                scholarship_id = request.POST.get("scholarship_id")
                scholarship = Scholarship.objects.get(id=scholarship_id) if scholarship_id else Scholarship()
                scholarship.title = request.POST.get("title", "").strip()
                scholarship.provider = request.POST.get("provider", "").strip()
                scholarship.description = request.POST.get("description", "").strip()
                scholarship.amount = _decimal_field(request.POST.get("amount"), "amount")
                scholarship.minimum_cgpa = _decimal_field(
                    request.POST.get("minimum_cgpa"),
                    "minimum CGPA",
                    maximum=Decimal("10.00"),
                )
                scholarship.deadline = date.fromisoformat(request.POST.get("deadline", ""))
                scholarship.application_link = request.POST.get("application_link", "").strip()
                scholarship.is_active = request.POST.get("is_active") == "on"

                if not scholarship.title or not scholarship.provider or not scholarship.description:
                    raise ValueError("Title, provider, and description are required.")

                scholarship.save()
                messages.success(request, "Scholarship details saved successfully.")
            except (Scholarship.DoesNotExist, ValueError):
                messages.error(request, "Could not save scholarship. Check the form values.")

            return redirect("admin_dashboard")

        if action == "toggle_scholarship":
            scholarship = get_object_or_404(Scholarship, id=request.POST.get("scholarship_id"))
            scholarship.is_active = not scholarship.is_active
            scholarship.save(update_fields=["is_active", "updated_at"])
            messages.success(request, "Scholarship availability updated.")
            return redirect("admin_dashboard")

        if action == "update_application":
            application = get_object_or_404(Application, id=request.POST.get("application_id"))
            status = request.POST.get("status")
            comments = request.POST.get("comments", "").strip()

            if status not in dict(Application.STATUS_CHOICES):
                messages.error(request, "Choose a valid application status.")
                return redirect("admin_dashboard")

            application.status = status
            application.comments = comments
            application.save()

            Notification.objects.create(
                student=application.student,
                title="Application status updated",
                message=f"Your application for {application.scholarship.title} is now {application.get_status_display()}.",
                notification_type=Notification.TYPE_STATUS,
            )
            messages.success(request, "Application status updated and student notified.")
            return redirect("admin_dashboard")

    edit_scholarship = None
    edit_id = request.GET.get("edit")
    if edit_id:
        edit_scholarship = get_object_or_404(Scholarship, id=edit_id)

    scholarships = Scholarship.objects.all()
    applications = Application.objects.select_related("student", "scholarship").all()
    pending_count = applications.filter(status=Application.STATUS_SUBMITTED).count()

    context = {
        "admin_user": admin_user,
        "scholarships": scholarships,
        "applications": applications,
        "edit_scholarship": edit_scholarship,
        "status_choices": Application.STATUS_CHOICES,
        "total_scholarships": scholarships.count(),
        "active_scholarships": scholarships.filter(is_active=True).count(),
        "total_applications": applications.count(),
        "pending_count": pending_count,
    }
    return render(request, 'adminapp/admin_dashboard.html', context)
