from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import JobSeeker, JobProvider, JobApplication
# ===========================
# HOME PAGE
# ===========================
def home(request):
    return render(request, 'home.html')


# ===========================
# JOB SEEKER SIGNUP
# ===========================
def signup_jobseeker(request):
    if request.method == "POST":
        full_name = request.POST.get("full_name")
        email = request.POST.get("email")
        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("signup_jobseeker")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=full_name
        )

        JobSeeker.objects.create(user=user)

        return redirect("/login-jobseeker/")

    return render(request, "signup_jobseeker.html")


# ===========================
# JOB SEEKER LOGIN
# ===========================
def login_jobseeker(request):
    if request.method == 'POST':
        username_or_email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        # Accept email or username
        if '@' in username_or_email:
            try:
                u = User.objects.get(email=username_or_email)
                username = u.username
            except User.DoesNotExist:
                username = None
        else:
            username = username_or_email

        user = None
        if username:
            user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('jobseeker_dashboard')

        messages.error(request, "Invalid credentials.")

    return render(request, 'login_jobseeker.html')


# ===========================
# JOB SEEKER DASHBOARD
# ===========================
@login_required(login_url='login_jobseeker')
def jobseeker_dashboard(request):

    context = {
        "user": request.user,
        "recommended_jobs": [
            {"title": "Software Developer", "company": "Google", "location": "Bengaluru"},
            {"title": "Frontend Developer", "company": "TCS", "location": "Mumbai"},
        ],
        "recent_applications": [
            {"title": "Python Developer", "company": "Infosys", "status": "Under Review"},
            {"title": "Django Developer", "company": "Wipro", "status": "Shortlisted"},
        ],
    }

    return render(request, 'dashboard_jobseeker.html', context)


# ================================================================
# JOB PROVIDER MODULE
# ================================================================

# -----------------------------
# JOB PROVIDER SIGNUP
# -----------------------------
def signup_jobprovider(request):
    if request.method == 'POST':
        company_name = request.POST.get('company_name')
        company_email = request.POST.get('company_email')
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not all([company_name, company_email, username, password]):
            messages.error(request, "All fields are required")
            return render(request, 'signup_jobprovider.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, 'signup_jobprovider.html')

        if JobProvider.objects.filter(company_email=company_email).exists():
            messages.error(request, "Company email already registered")
            return render(request, 'signup_jobprovider.html')

        # Create User
        user = User.objects.create_user(
            username=username,
            email=company_email,
            password=password
        )

        # Create JobProvider profile
        JobProvider.objects.create(
            user=user,
            company_name=company_name,
            company_email=company_email
        )

        return redirect('login_jobprovider')

    return render(request, 'signup_jobprovider.html')


# -----------------------------
# JOB PROVIDER LOGIN
# -----------------------------
def login_jobprovider(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()

        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username
        except User.DoesNotExist:
            messages.error(request, "Invalid Email or Password")
            return render(request, 'login_jobprovider.html')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('jobprovider_dashboard')

        messages.error(request, "Invalid Email or Password")

    return render(request, 'login_jobprovider.html')


# -----------------------------
# JOB PROVIDER DASHBOARD
# -----------------------------
@login_required(login_url='login_jobprovider')
def jobprovider_dashboard(request):

    sample_jobs = [
        {"title": "Python Developer", "applicants": 12},
        {"title": "UI/UX Designer", "applicants": 8},
    ]

    return render(request, 'dashboard_jobprovider.html')


# -----------------------------
# LOGOUT
# -----------------------------
def logout_view(request):
    logout(request)
    return redirect('home')
def signup_jobprovider(request):
    return render(request, 'signup_jobprovider.html')


def is_admin(user):
    return user.is_superuser

@login_required
def admin_dashboard(request, jobpost=None):
    if not request.user.is_staff:
        return redirect('login')

    context = {
        'total_job_seekers': JobSeeker.objects.count(),
        'total_job_providers': JobProvider.objects.count(),
        'active_job_posts': jobpost.objects.filter(is_active=True).count(),
        'total_applications': JobApplication.objects.count(),
        'recent_job_seekers': JobSeeker.objects.order_by('-created_at')[:5]
    }

    return render(request, 'admin_dashboard.html', context)

def admin_login(request):
    # default admin credentials
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "admin123"

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            # store admin session
            request.session['admin_logged_in'] = True
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Invalid Admin Username or Password")

    return render(request, 'admin_login.html')


# ================= ADMIN DASHBOARD =================
def admin_dashboard(request):
    # protect dashboard
    if not request.session.get('admin_logged_in'):
        return redirect('admin_login')

    return render(request, 'admin_dashboard.html')


# ================= ADMIN LOGOUT =================
def admin_logout(request):
    request.session.flush()
    return redirect('admin_login')
