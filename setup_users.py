"""
Run this script after migrations to create test users:
python setup_users.py
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'waste_management.settings')
django.setup()

from django.contrib.auth.models import User
from waste_app.models import UserProfile

def create_users():
    # Create citizen
    if not User.objects.filter(username='citizen1').exists():
        citizen = User.objects.create_user(
            username='citizen1',
            password='pass123',
            email='citizen@example.com',
            first_name='John',
            last_name='Doe'
        )
        UserProfile.objects.create(user=citizen, role='citizen')
        print("✓ Citizen user created: citizen1 / pass123")
    
    # Create admin
    if not User.objects.filter(username='admin1').exists():
        admin = User.objects.create_user(
            username='admin1',
            password='pass123',
            email='admin@example.com',
            first_name='Admin',
            last_name='User'
        )
        UserProfile.objects.create(user=admin, role='admin')
        print("✓ Admin user created: admin1 / pass123")
    
    # Create collectors (managed by admin only, no login)
    for i in range(1, 4):
        username = f'collector{i}'
        if not User.objects.filter(username=username).exists():
            collector = User.objects.create_user(
                username=username,
                password='',
                email=f'collector{i}@example.com',
                first_name=f'Collector',
                last_name=f'{i}'
            )
            collector.set_unusable_password()
            collector.save()
            UserProfile.objects.create(user=collector, role='collector')
            print(f"✓ Collector created: {username} (managed by admin)")
    
    print("\n✅ All users created successfully!")
    print("\nLogin credentials:")
    print("  Citizen: citizen1 / pass123")
    print("  Admin: admin1 / pass123")
    print("  Collectors: Managed by admin (no login access)")

if __name__ == '__main__':
    create_users()
