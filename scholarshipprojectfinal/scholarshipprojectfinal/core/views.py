from django.shortcuts import redirect, render


def home(request):
    return render(request, 'core/home.html')


def about(request):
    return render(request, 'about/about.html')


def status(request):
    return render(request, 'studentapp/status.html')


def dashboard(request):
    if request.session.get("role") == "admin":
        return redirect("admin_dashboard")
    if request.session.get("role") == "student":
        return redirect("student_dashboard")
    return render(request, 'core/dashboard.html')
