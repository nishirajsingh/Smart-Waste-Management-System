@echo off
echo ========================================
echo Smart Waste Management System - Setup
echo ========================================
echo.

echo Step 1: Installing dependencies...
pip install -r requirements.txt
echo.

echo Step 2: Creating database tables...
python manage.py makemigrations
python manage.py migrate
echo.

echo Step 3: Creating test users...
python setup_users.py
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the server, run:
echo   python manage.py runserver
echo.
echo Then visit: http://127.0.0.1:8000/
echo.
echo Login Credentials:
echo   Citizen: citizen1 / pass123
echo   Admin:   admin1 / pass123
echo.
pause
