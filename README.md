# Smart Waste Management System

A Django-based waste management system with location-based text input (no maps required).

## Features

- **Citizen Portal**: Sign up and report waste using Area, Street, and Landmark details
- **Admin Dashboard**: View all reports, filter by area, assign collectors, update status
- **Status Tracking**: Pending → Assigned → In Progress → Resolved
- **Modern UI**: Clean, responsive design with emerald green theme

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Create Test Users
```bash
python setup_users.py
```

### 4. Run Server
```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000/

## Quick Setup (Windows)

Run the automated setup:
```bash
setup.bat
```

## User Roles

- **Citizen**: Sign up → Report waste → Track status
- **Admin**: Login → View all reports → Filter by area → Assign collectors → Update status
- **Collector**: Managed by admin (no login access)

## Default Login Credentials

- **Citizen**: username: `citizen1`, password: `pass123`
- **Admin**: username: `admin1`, password: `pass123`
- **Collectors**: Managed by admin only (no login)

## Project Structure

```
waste_management/
├── manage.py
├── requirements.txt
├── waste_management/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── waste_app/
    ├── models.py          # UserProfile, WasteRequest
    ├── views.py           # Authentication, CRUD operations
    ├── urls.py            # URL routing
    ├── admin.py           # Django admin configuration
    ├── templates/         # HTML templates
    │   ├── base.html
    │   ├── landing.html
    │   ├── signup.html
    │   ├── login.html
    │   ├── citizen_dashboard.html
    │   ├── admin_dashboard.html
    │   └── report_form.html
    └── static/
        └── css/
            └── style.css  # Modern emerald green theme
```

## Database Schema

### UserProfile
- user (FK to User)
- role (citizen/admin/collector)

### WasteRequest
- citizen (FK to User)
- area (CharField)
- street (CharField)
- landmark (CharField)
- waste_type (dry/wet/hazardous)
- description (TextField)
- status (pending/assigned/in_progress/resolved)
- assigned_to (FK to User, nullable)
- created_at (DateTime)
- updated_at (DateTime)

## URLs

- `/` - Landing page
- `/signup/` - Citizen registration
- `/login/` - Login page
- `/logout/` - Logout
- `/citizen/` - Citizen dashboard
- `/report/` - Waste report form
- `/admin_dashboard/` - Admin dashboard
- `/assign/<id>/` - Assign collector
- `/update-status/<id>/` - Update request status

## Team

Developed by:
- **Nishiraj Singh Panwar** (2403031461035)
- **Gopal Kumar Purbey** (2403031460673)
- **Vishal Singh** (240301460664)

## Technology Stack

- **Backend**: Django 4.2+
- **Database**: SQLite (default)
- **Frontend**: HTML5, CSS3
- **Authentication**: Django built-in auth

## License

© 2026 Smart Waste Management System. All rights reserved.
