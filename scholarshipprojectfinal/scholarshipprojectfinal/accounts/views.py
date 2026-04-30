from decimal import Decimal, InvalidOperation

from django.shortcuts import render, redirect
from .models import User
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password


VALID_ROLES = {'admin', 'student'}


def _parse_cgpa(value, required=False):
    if not value:
        if required:
            return None, 'CGPA is required for student accounts.'
        return None, None

    try:
        cgpa = Decimal(value)
    except InvalidOperation:
        return None, 'Enter a valid CGPA.'

    if cgpa < Decimal('0') or cgpa > Decimal('10'):
        return None, 'CGPA must be between 0 and 10.'

    return cgpa.quantize(Decimal('0.01')), None


def register(request):
    if request.method == "POST":
        fullname = request.POST.get("fullname")
        email = request.POST.get("email")
        username = request.POST.get("username")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")
        role = request.POST.get("role")
        cgpa_value = request.POST.get("cgpa")

        if role not in VALID_ROLES:
            messages.error(request, "Select a valid role")
            return redirect("register")

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("register")

        cgpa, cgpa_error = _parse_cgpa(cgpa_value, required=(role == "student"))
        if cgpa_error:
            messages.error(request, cgpa_error)
            return redirect("register")

        User.objects.create(
            fullname=fullname,
            email=email,
            username=username,
            password=make_password(password1),
            role=role,
            cgpa=cgpa,
        )

        messages.success(request, "Account created successfully")
        return redirect("login")

    return render(request, "accounts/register.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        selected_role = request.POST.get("role")

        if selected_role not in VALID_ROLES:
            messages.error(request, "Select a valid role")
            return redirect("login")

        try:
            user = User.objects.get(username=username)

            if check_password(password, user.password):
                if user.role != selected_role:
                    messages.error(request, "Selected role does not match this account")
                    return redirect("login")

                request.session["user_id"] = user.id
                request.session["username"] = user.username
                request.session["fullname"] = user.fullname
                request.session["role"] = user.role

                if user.role == "admin":
                    return redirect("admin_dashboard")

                return redirect("student_dashboard")

            else:
                messages.error(request, "Invalid password")
                return redirect("login")

        except User.DoesNotExist:
            messages.error(request, "Username does not exist")
            return redirect("login")

    return render(request, "accounts/login.html")


def logout_view(request):
    request.session.flush()
    messages.success(request, "You have been logged out")
    return redirect("home")
