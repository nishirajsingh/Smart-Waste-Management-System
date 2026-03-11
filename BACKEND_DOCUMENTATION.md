# Complete Backend Explanation - Smart Waste Management System

## Table of Contents
1. [Project Structure Overview](#1-project-structure-overview)
2. [settings.py - Project Configuration](#2-settingspy---project-configuration)
3. [models.py - Database Schema](#3-modelspy---database-schema)
4. [views.py - Business Logic](#4-viewspy---business-logic)
5. [urls.py - URL Routing](#5-urlspy---url-routing)
6. [Authentication Flow](#6-authentication-flow)
7. [Database Queries Explained](#7-database-queries-explained)
8. [Security Features](#8-security-features)
9. [Data Flow Example](#9-data-flow-example)
10. [Key Django Concepts Used](#10-key-django-concepts-used)

---

## 1. Project Structure Overview

```
waste_management/
├── waste_management/     # Main project configuration
│   ├── settings.py      # Project settings
│   ├── urls.py          # Root URL routing
│   └── wsgi.py          # WSGI server config
└── waste_app/           # Main application
    ├── models.py        # Database models
    ├── views.py         # Business logic
    ├── urls.py          # App URL routing
    └── admin.py         # Admin panel config
```

---

## 2. settings.py - Project Configuration

```python
# Core Settings
SECRET_KEY = 'django-insecure-dev-key-change-in-production'
DEBUG = True  # Shows detailed errors (disable in production)
ALLOWED_HOSTS = []  # Domains allowed to access the app

# Installed Apps
INSTALLED_APPS = [
    'django.contrib.admin',      # Admin panel
    'django.contrib.auth',       # User authentication
    'django.contrib.contenttypes',
    'django.contrib.sessions',   # Session management
    'django.contrib.messages',   # Flash messages
    'django.contrib.staticfiles',
    'waste_app',                 # Our custom app
]

# Database Configuration
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',  # Using SQLite
        'NAME': BASE_DIR / 'db.sqlite3',         # Database file location
    }
}

# Authentication Settings
LOGIN_URL = '/login/'           # Redirect here if not logged in
LOGIN_REDIRECT_URL = '/'        # Redirect after successful login
```

**Key Points:**
- SQLite is used (file-based database, no server needed)
- Django's built-in authentication system handles users
- Sessions store user login state in cookies

---

## 3. models.py - Database Schema

### UserProfile Model

```python
class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('citizen', 'Citizen'),
        ('admin', 'Municipal Admin'),
        ('collector', 'Collector'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='citizen')
```

**Explanation:**
- **OneToOneField**: Each Django User has exactly ONE UserProfile
- **on_delete=CASCADE**: If User is deleted, UserProfile is also deleted
- **role field**: Stores user type (citizen/admin/collector)
- **ROLE_CHOICES**: Dropdown options in forms/admin

**Database Table:**
```
waste_app_userprofile
├── id (Primary Key)
├── user_id (Foreign Key → auth_user.id)
└── role (VARCHAR)
```

---

### WasteRequest Model

```python
class WasteRequest(models.Model):
    WASTE_TYPE_CHOICES = [
        ('dry', 'Dry Waste'),
        ('wet', 'Wet Waste'),
        ('hazardous', 'Hazardous Waste'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    ]
    
    citizen = models.ForeignKey(User, on_delete=models.CASCADE, related_name='waste_requests')
    area = models.CharField(max_length=100)
    street = models.CharField(max_length=100)
    landmark = models.CharField(max_length=200)
    waste_type = models.CharField(max_length=20, choices=WASTE_TYPE_CHOICES)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_requests')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

**Field Explanations:**

| Field | Type | Purpose |
|-------|------|---------|
| `citizen` | ForeignKey | Who reported the waste |
| `area` | CharField | Location: Area/Ward |
| `street` | CharField | Location: Street name |
| `landmark` | CharField | Location: Nearby landmark |
| `waste_type` | CharField | dry/wet/hazardous |
| `description` | TextField | Details about the waste |
| `status` | CharField | Current status of request |
| `assigned_to` | ForeignKey | Which collector is assigned (nullable) |
| `created_at` | DateTime | Auto-set when created |
| `updated_at` | DateTime | Auto-updated on save |

**Key Relationships:**
- `citizen` → User (Many-to-One): One user can create many requests
- `assigned_to` → User (Many-to-One): One collector can be assigned to many requests
- `on_delete=SET_NULL`: If collector is deleted, request remains but assigned_to becomes NULL

**Database Table:**
```
waste_app_wasterequest
├── id (Primary Key)
├── citizen_id (Foreign Key → auth_user.id)
├── area (VARCHAR)
├── street (VARCHAR)
├── landmark (VARCHAR)
├── waste_type (VARCHAR)
├── description (TEXT)
├── status (VARCHAR)
├── assigned_to_id (Foreign Key → auth_user.id, nullable)
├── created_at (DATETIME)
└── updated_at (DATETIME)
```

---

## 4. views.py - Business Logic

### Landing Page

```python
def landing(request):
    return render(request, 'landing.html')
```
- Simple view that renders the homepage
- No authentication required

---

### User Signup

```python
def user_signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # Validation
        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return render(request, 'signup.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'signup.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return render(request, 'signup.html')
        
        # Create user
        user = User.objects.create_user(username=username, email=email, password=password)
        UserProfile.objects.create(user=user, role='citizen')
        login(request, user)  # Auto-login after signup
        messages.success(request, 'Account created successfully!')
        return redirect('citizen_dashboard')
    return render(request, 'signup.html')
```

**Flow:**
1. **GET request**: Show signup form
2. **POST request**: Process form data
3. **Validation**: Check password match, unique username/email
4. **Create User**: `User.objects.create_user()` hashes password automatically
5. **Create Profile**: Link UserProfile with role='citizen'
6. **Auto-login**: `login(request, user)` creates session
7. **Redirect**: Send to citizen dashboard

---

### User Login

```python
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
```

**Flow:**
1. **authenticate()**: Checks username/password against database
2. **login()**: Creates session cookie
3. **Role-based redirect**: Admin → admin dashboard, Citizen → citizen dashboard
4. **Session storage**: Django stores user ID in encrypted cookie

---

### Citizen Dashboard

```python
@login_required
def citizen_dashboard(request):
    profile = UserProfile.objects.get(user=request.user)
    if profile.role != 'citizen':
        return redirect('admin_dashboard')
    requests = WasteRequest.objects.filter(citizen=request.user)
    return render(request, 'citizen_dashboard.html', {'requests': requests})
```

**Key Concepts:**
- `@login_required`: Decorator that redirects to login if not authenticated
- `request.user`: Current logged-in user (provided by Django)
- **Role check**: Ensure only citizens access this view
- **Query**: Get all waste requests created by this user
- **Context**: Pass `requests` to template

---

### Report Waste

```python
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
```

**Flow:**
1. **GET**: Show empty form
2. **POST**: Create new WasteRequest
3. **Auto-fill**: `citizen=request.user` (current user)
4. **Default status**: 'pending' (set in model)
5. **Flash message**: Success notification
6. **Redirect**: Back to dashboard

---

### Admin Dashboard

```python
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
```

**Advanced Queries:**

1. **Filter by area**:
```python
requests.filter(area__icontains=area_filter)
# __icontains = case-insensitive contains
# SQL: WHERE area LIKE '%filter%'
```

2. **Get collectors**:
```python
User.objects.filter(userprofile__role='collector')
# Joins User with UserProfile table
# SQL: JOIN waste_app_userprofile ON user_id WHERE role='collector'
```

3. **Get unique areas**:
```python
WasteRequest.objects.values_list('area', flat=True).distinct()
# Returns: ['Ward 1', 'Ward 2', 'Downtown']
```

---

### Assign Collector

```python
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
```

**Key Functions:**
- `get_object_or_404()`: Get object or return 404 error
- **Update fields**: Change assigned_to and status
- `.save()`: Commit changes to database
- **Auto-update**: `updated_at` field automatically updates

---

### Update Status

```python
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
```

**Status Workflow:**
```
pending → assigned → in_progress → resolved
```

---

## 5. urls.py - URL Routing

```python
urlpatterns = [
    path('', views.landing, name='landing'),
    path('signup/', views.user_signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('citizen/', views.citizen_dashboard, name='citizen_dashboard'),
    path('report/', views.report_waste, name='report_waste'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('assign/<int:request_id>/', views.assign_collector, name='assign_collector'),
    path('update-status/<int:request_id>/', views.update_status, name='update_status'),
]
```

**URL Pattern Breakdown:**

| URL | View | Name | Parameters |
|-----|------|------|------------|
| `/` | landing | landing | None |
| `/signup/` | user_signup | signup | None |
| `/login/` | user_login | login | None |
| `/assign/5/` | assign_collector | assign_collector | request_id=5 |

**Dynamic URLs:**
```python
path('assign/<int:request_id>/', ...)
# <int:request_id> captures integer from URL
# /assign/5/ → request_id = 5
```

---

## 6. Authentication Flow

### How Django Sessions Work:

1. **User logs in** → Django creates session
2. **Session stored** → Database table `django_session`
3. **Cookie sent** → Browser receives `sessionid` cookie
4. **Future requests** → Browser sends cookie with every request
5. **Django checks** → Validates session and loads user

**Session Table:**
```
django_session
├── session_key (Primary Key, random string)
├── session_data (Encrypted user data)
└── expire_date (When session expires)
```

### @login_required Decorator:

```python
@login_required
def citizen_dashboard(request):
    # This code only runs if user is logged in
```

**Behind the scenes:**
1. Check if `request.user.is_authenticated`
2. If False → Redirect to `/login/`
3. If True → Execute view function

---

## 7. Database Queries Explained

### Create (INSERT)
```python
WasteRequest.objects.create(
    citizen=request.user,
    area='Ward 5',
    waste_type='dry'
)
# SQL: INSERT INTO waste_app_wasterequest (citizen_id, area, waste_type) 
#      VALUES (1, 'Ward 5', 'dry')
```

### Read (SELECT)
```python
# Get all
WasteRequest.objects.all()
# SQL: SELECT * FROM waste_app_wasterequest

# Filter
WasteRequest.objects.filter(citizen=request.user)
# SQL: SELECT * FROM waste_app_wasterequest WHERE citizen_id = 1

# Get one
WasteRequest.objects.get(id=5)
# SQL: SELECT * FROM waste_app_wasterequest WHERE id = 5
```

### Update
```python
waste_request = WasteRequest.objects.get(id=5)
waste_request.status = 'resolved'
waste_request.save()
# SQL: UPDATE waste_app_wasterequest SET status='resolved' WHERE id=5
```

### Delete
```python
waste_request.delete()
# SQL: DELETE FROM waste_app_wasterequest WHERE id=5
```

---

## 8. Security Features

### CSRF Protection
```html
<form method="post">
    {% csrf_token %}
    <!-- Form fields -->
</form>
```
- Prevents Cross-Site Request Forgery attacks
- Django generates unique token for each session
- Token validated on POST requests

### Password Hashing
```python
User.objects.create_user(username='user', password='pass123')
# Password is hashed using PBKDF2 algorithm
# Stored as: pbkdf2_sha256$260000$...
```

### SQL Injection Prevention
```python
# Django ORM automatically escapes queries
WasteRequest.objects.filter(area=user_input)
# Safe from SQL injection
```

---

## 9. Data Flow Example

**Scenario: Citizen reports waste**

1. **User clicks "New Report"** → GET `/report/`
2. **Server**: `report_waste()` view renders form
3. **User fills form** → POST `/report/` with data
4. **Server**:
   ```python
   WasteRequest.objects.create(
       citizen=request.user,  # User ID from session
       area='Ward 5',
       street='Main St',
       landmark='City Hall',
       waste_type='dry',
       description='Plastic bottles'
   )
   ```
5. **Database**: New row inserted
6. **Server**: Redirect to `/citizen/`
7. **Browser**: Shows dashboard with new request

---

## 10. Key Django Concepts Used

| Concept | Purpose | Example |
|---------|---------|---------|
| **Models** | Database tables | `class WasteRequest(models.Model)` |
| **Views** | Business logic | `def citizen_dashboard(request)` |
| **Templates** | HTML rendering | `render(request, 'dashboard.html')` |
| **ORM** | Database queries | `WasteRequest.objects.filter()` |
| **Migrations** | Database schema changes | `python manage.py migrate` |
| **Admin** | Built-in admin panel | `admin.site.register(WasteRequest)` |
| **Auth** | User management | `login()`, `logout()`, `authenticate()` |
| **Messages** | Flash notifications | `messages.success()` |
| **Forms** | Data validation | `request.POST.get('field')` |

---

## Summary

This Django backend uses the **MVT (Model-View-Template)** pattern:

- **Models**: Define database structure (UserProfile, WasteRequest)
- **Views**: Handle business logic and user requests
- **Templates**: Render HTML with dynamic data
- **ORM**: Interact with database without writing SQL
- **Authentication**: Built-in user management system
- **Security**: CSRF protection, password hashing, SQL injection prevention

The system efficiently manages waste collection requests with role-based access control for citizens and admins.
