from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile, WasteRequest

def landing(request):
    return render(request, 'landing.html')

def user_signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return render(request, 'signup.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'signup.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return render(request, 'signup.html')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        UserProfile.objects.create(user=user, role='citizen')
        login(request, user)
        messages.success(request, 'Account created successfully!')
        return redirect('citizen_dashboard')
    return render(request, 'signup.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            profile = UserProfile.objects.get(user=user)
            if profile.role == 'admin':
                return redirect('admin_dashboard')
            return redirect('citizen_dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'login.html')

def user_logout(request):
    logout(request)
    return redirect('landing')

@login_required
def citizen_dashboard(request):
    profile = UserProfile.objects.get(user=request.user)
    if profile.role != 'citizen':
        return redirect('admin_dashboard')
    requests = WasteRequest.objects.filter(citizen=request.user)
    return render(request, 'citizen_dashboard.html', {'requests': requests})

@login_required
def report_waste(request):
    if request.method == 'POST':
        WasteRequest.objects.create(
            citizen=request.user,
            area=request.POST.get('area'),
            street=request.POST.get('street'),
            landmark=request.POST.get('landmark'),
            waste_type=request.POST.get('waste_type'),
            description=request.POST.get('description')
        )
        messages.success(request, 'Waste report submitted successfully!')
        return redirect('citizen_dashboard')
    return render(request, 'report_form.html')

@login_required
def admin_dashboard(request):
    profile = UserProfile.objects.get(user=request.user)
    if profile.role != 'admin':
        return redirect('citizen_dashboard')
    
    area_filter = request.GET.get('area', '')
    requests = WasteRequest.objects.all()
    if area_filter:
        requests = requests.filter(area__icontains=area_filter)
    
    collectors = User.objects.filter(userprofile__role='collector')
    areas = WasteRequest.objects.values_list('area', flat=True).distinct()
    
    return render(request, 'admin_dashboard.html', {
        'requests': requests,
        'collectors': collectors,
        'areas': areas,
        'area_filter': area_filter
    })

@login_required
def assign_collector(request, request_id):
    profile = UserProfile.objects.get(user=request.user)
    if profile.role != 'admin':
        return redirect('citizen_dashboard')
    
    waste_request = get_object_or_404(WasteRequest, id=request_id)
    collector_id = request.POST.get('collector_id')
    if collector_id:
        collector = User.objects.get(id=collector_id)
        waste_request.assigned_to = collector
        waste_request.status = 'assigned'
        waste_request.save()
        messages.success(request, 'Collector assigned successfully!')
    return redirect('admin_dashboard')

@login_required
def update_status(request, request_id):
    profile = UserProfile.objects.get(user=request.user)
    if profile.role != 'admin':
        return redirect('citizen_dashboard')
    
    waste_request = get_object_or_404(WasteRequest, id=request_id)
    new_status = request.POST.get('status')
    if new_status:
        waste_request.status = new_status
        waste_request.save()
        messages.success(request, 'Status updated successfully!')
    return redirect('admin_dashboard')
