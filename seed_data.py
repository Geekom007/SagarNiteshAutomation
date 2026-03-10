"""
SAGAR NITESH AUTOMATIONS — Data Seed Script
Run: python manage.py shell < seed_data.py
Or as management command
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sagar_nitesh_automations.settings')
django.setup()

from society_app.models import User, Flat, Maintenance, Complaint, Notice, Visitor
from django.utils import timezone
from datetime import date, timedelta

print("🌱 Seeding database for SAGAR NITESH AUTOMATIONS...")

# ── USERS ──
# Admin
admin, _ = User.objects.get_or_create(username='admin', defaults={
    'email': 'admin@sna.com', 'role': 'admin',
    'phone': '9876543210', 'first_name': 'Sagar', 'last_name': 'Sharma',
    'is_staff': True, 'is_superuser': True,
})
admin.set_password('admin123')
admin.save()
print(f"  ✓ Admin: admin / admin123")

# Resident 1
r1, _ = User.objects.get_or_create(username='resident1', defaults={
    'email': 'resident1@sna.com', 'role': 'resident',
    'phone': '9123456789', 'first_name': 'Nitesh', 'last_name': 'Kumar', 'flat': 'A-101',
})
r1.set_password('resident123')
r1.save()
print(f"  ✓ Resident: resident1 / resident123  (Flat A-101)")

# Resident 2
r2, _ = User.objects.get_or_create(username='resident2', defaults={
    'email': 'priya@sna.com', 'role': 'resident',
    'phone': '9876541230', 'first_name': 'Priya', 'last_name': 'Patel', 'flat': 'A-102',
})
r2.set_password('resident123')
r2.save()

# Resident 3
r3, _ = User.objects.get_or_create(username='resident3', defaults={
    'email': 'amit@sna.com', 'role': 'resident',
    'phone': '9765432109', 'first_name': 'Amit', 'last_name': 'Verma', 'flat': 'B-201',
})
r3.set_password('resident123')
r3.save()

# Security
guard, _ = User.objects.get_or_create(username='guard1', defaults={
    'email': 'guard1@sna.com', 'role': 'security',
    'phone': '9988776655', 'first_name': 'Ramesh', 'last_name': 'Singh',
})
guard.set_password('guard123')
guard.save()
print(f"  ✓ Security: guard1 / guard123")

# ── FLATS ──
flat_data = [
    ('A-101', 'A', 1, '2BHK', '1200 sqft', r1, True),
    ('A-102', 'A', 1, '3BHK', '1500 sqft', r2, True),
    ('A-103', 'A', 1, '1BHK', '900 sqft',  None, False),
    ('B-201', 'B', 2, '2BHK', '1200 sqft', r3, True),
    ('B-202', 'B', 2, '3BHK', '1500 sqft', None, False),
    ('C-301', 'C', 3, '4BHK', '1800 sqft', None, False),
]
for fn, blk, fl, ftype, area, owner, occupied in flat_data:
    flat, created = Flat.objects.get_or_create(flat_number=fn, defaults={
        'block': blk, 'floor': fl, 'flat_type': ftype, 'area': area,
        'owner': owner, 'is_occupied': occupied,
    })
print(f"  ✓ {Flat.objects.count()} flats created")

# ── MAINTENANCE ──
f1 = Flat.objects.get(flat_number='A-101')
f2 = Flat.objects.get(flat_number='A-102')
f3 = Flat.objects.get(flat_number='B-201')

maint_data = [
    (f1, r1, 3500, 'March', 2025, 'paid', date(2025, 3, 5)),
    (f1, r1, 3500, 'February', 2025, 'paid', date(2025, 2, 4)),
    (f1, r1, 3500, 'January', 2025, 'pending', None),
    (f2, r2, 4200, 'March', 2025, 'paid', date(2025, 3, 7)),
    (f2, r2, 4200, 'February', 2025, 'paid', date(2025, 2, 6)),
    (f3, r3, 3500, 'March', 2025, 'pending', None),
    (f3, r3, 3500, 'February', 2025, 'paid', date(2025, 2, 10)),
]
for flat, res, amt, mon, yr, st, pd in maint_data:
    Maintenance.objects.get_or_create(flat=flat, month=mon, year=yr, defaults={
        'resident': res, 'amount': amt, 'status': st, 'payment_date': pd,
    })
print(f"  ✓ {Maintenance.objects.count()} maintenance records created")

# ── COMPLAINTS ──
if Complaint.objects.count() == 0:
    Complaint.objects.create(resident=r1, flat='A-101', title='Water leakage in bathroom',
        description='Continuous water leakage from the ceiling since last 3 days. Need urgent repair.',
        category='plumbing', status='inprogress')
    Complaint.objects.create(resident=r2, flat='A-102', title='Elevator not working',
        description='The elevator in Block A is out of service since morning.',
        category='maintenance', status='open')
    Complaint.objects.create(resident=r3, flat='B-201', title='Parking space encroachment',
        description='Someone has parked in my allocated parking slot repeatedly.',
        category='parking', status='resolved',
        admin_note='Issue resolved. Warning issued to resident.')
    print(f"  ✓ {Complaint.objects.count()} complaints created")

# ── NOTICES ──
if Notice.objects.count() == 0:
    Notice.objects.create(title='Society Annual General Meeting',
        description='Annual General Meeting will be held on March 15, 2025 at 6:00 PM in the Society Hall. All residents are requested to attend mandatorily.',
        priority='high', created_by=admin)
    Notice.objects.create(title='Water Supply Disruption — March 12',
        description='There will be a planned water supply disruption on March 12 from 9 AM to 2 PM due to maintenance work on the main pipeline. Please store water accordingly.',
        priority='medium', created_by=admin)
    Notice.objects.create(title='Garbage Collection Schedule Update',
        description='From next week, garbage will be collected at 7:00 AM instead of 8:00 AM. Please ensure bins are placed outside before 7 AM.',
        priority='low', created_by=admin)
    print(f"  ✓ {Notice.objects.count()} notices created")

# ── VISITORS ──
if Visitor.objects.count() == 0:
    Visitor.objects.create(name='Suresh Kumar', phone='9811223344', flat='A-101',
        vehicle_number='DL-01-AB-1234', purpose='Personal Visit',
        entry_time=timezone.now() - timedelta(hours=2),
        exit_time=timezone.now() - timedelta(hours=1), status='exited', security_guard=guard)
    Visitor.objects.create(name='Meena Sharma', phone='9922334455', flat='B-201',
        purpose='Delivery', entry_time=timezone.now() - timedelta(minutes=30),
        status='inside', security_guard=guard)
    Visitor.objects.create(name='Delivery Person', phone='9033445566', flat='A-102',
        vehicle_number='DL-05-CD-5678', purpose='Parcel Delivery',
        entry_time=timezone.now() - timedelta(hours=4),
        exit_time=timezone.now() - timedelta(hours=3, minutes=45), status='exited', security_guard=guard)
    print(f"  ✓ {Visitor.objects.count()} visitor records created")

print("\n✅ Database seeded successfully!")
print("─" * 40)
print("Login credentials:")
print("  Admin   → admin / admin123")
print("  Resident→ resident1 / resident123")
print("  Security→ guard1 / guard123")
print("─" * 40)
print("Run: python manage.py runserver")
print("Open: http://127.0.0.1:8000")
