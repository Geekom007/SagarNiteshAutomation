"""
SAGAR NITESH AUTOMATIONS — Database Models
All models for Society Management System
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


# ─────────────────────────────────────────────
# CUSTOM USER MODEL
# ─────────────────────────────────────────────
class User(AbstractUser):
    """
    Extended User model with role-based access.
    Roles: admin, resident, security
    """
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('resident', 'Resident'),
        ('security', 'Security Guard'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='resident')
    phone = models.CharField(max_length=15, blank=True, null=True)
    flat = models.CharField(max_length=20, blank=True, null=True, help_text="Flat number for residents")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"

    @property
    def is_admin_user(self):
        return self.role == 'admin'

    @property
    def is_resident(self):
        return self.role == 'resident'

    @property
    def is_security(self):
        return self.role == 'security'


# ─────────────────────────────────────────────
# FLAT MODEL
# ─────────────────────────────────────────────
class Flat(models.Model):
    """Represents a flat/apartment unit in the society."""
    BLOCK_CHOICES = [('A','Block A'), ('B','Block B'), ('C','Block C'), ('D','Block D')]
    TYPE_CHOICES  = [('1BHK','1 BHK'), ('2BHK','2 BHK'), ('3BHK','3 BHK'), ('4BHK','4 BHK')]

    flat_number = models.CharField(max_length=20, unique=True)
    block       = models.CharField(max_length=5, choices=BLOCK_CHOICES, default='A')
    floor       = models.PositiveIntegerField(default=1)
    flat_type   = models.CharField(max_length=10, choices=TYPE_CHOICES, default='2BHK')
    area        = models.CharField(max_length=30, blank=True, default='1200 sqft')
    owner       = models.ForeignKey(
        User, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='owned_flats',
        limit_choices_to={'role': 'resident'}
    )
    is_occupied = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['block', 'flat_number']

    def __str__(self):
        return f"{self.flat_number} (Block {self.block})"


# ─────────────────────────────────────────────
# MAINTENANCE MODEL
# ─────────────────────────────────────────────
class Maintenance(models.Model):
    """Monthly maintenance payment records."""
    STATUS_CHOICES = [('paid','Paid'), ('pending','Pending')]
    MONTH_CHOICES = [
        ('January','January'), ('February','February'), ('March','March'),
        ('April','April'), ('May','May'), ('June','June'),
        ('July','July'), ('August','August'), ('September','September'),
        ('October','October'), ('November','November'), ('December','December'),
    ]

    flat         = models.ForeignKey(Flat, on_delete=models.CASCADE, related_name='maintenance_records')
    resident     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='maintenance_payments', null=True, blank=True)
    amount       = models.DecimalField(max_digits=10, decimal_places=2, default=3500.00)
    month        = models.CharField(max_length=15, choices=MONTH_CHOICES)
    year         = models.PositiveIntegerField(default=2025)
    status       = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    payment_date = models.DateField(null=True, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-year', 'month']
        unique_together = ['flat', 'month', 'year']

    def __str__(self):
        return f"{self.flat} — {self.month} {self.year} ({self.status})"


# ─────────────────────────────────────────────
# COMPLAINT MODEL
# ─────────────────────────────────────────────
class Complaint(models.Model):
    """Resident complaints and their resolution tracking."""
    STATUS_CHOICES = [
        ('open',        'Open'),
        ('inprogress',  'In Progress'),
        ('resolved',    'Resolved'),
    ]
    CATEGORY_CHOICES = [
        ('plumbing',     'Plumbing'),
        ('electrical',   'Electrical'),
        ('maintenance',  'Maintenance'),
        ('parking',      'Parking'),
        ('noise',        'Noise'),
        ('security',     'Security'),
        ('cleanliness',  'Cleanliness'),
        ('other',        'Other'),
    ]

    resident   = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints')
    flat       = models.CharField(max_length=20, blank=True)
    title      = models.CharField(max_length=200)
    description= models.TextField()
    category   = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    status     = models.CharField(max_length=15, choices=STATUS_CHOICES, default='open')
    admin_note = models.TextField(blank=True, null=True, help_text="Admin response/note")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} — {self.resident.username} ({self.status})"


# ─────────────────────────────────────────────
# NOTICE MODEL
# ─────────────────────────────────────────────
class Notice(models.Model):
    """Society-wide notices posted by admin."""
    PRIORITY_CHOICES = [('high','High'), ('medium','Medium'), ('low','Low')]

    title       = models.CharField(max_length=200)
    description = models.TextField()
    priority    = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='low')
    created_by  = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='notices')
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.priority})"


# ─────────────────────────────────────────────
# VISITOR MODEL
# ─────────────────────────────────────────────
class Visitor(models.Model):
    """Visitor entry and exit records managed by security."""
    STATUS_CHOICES = [('inside','Inside'), ('exited','Exited')]

    name           = models.CharField(max_length=100)
    phone          = models.CharField(max_length=15)
    flat           = models.CharField(max_length=20, help_text="Flat being visited")
    vehicle_number = models.CharField(max_length=20, blank=True, null=True)
    purpose        = models.CharField(max_length=100, blank=True, default='Personal Visit')
    entry_time     = models.DateTimeField(default=timezone.now)
    exit_time      = models.DateTimeField(null=True, blank=True)
    security_guard = models.ForeignKey(
        User, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='visitor_entries',
        limit_choices_to={'role': 'security'}
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='inside')

    class Meta:
        ordering = ['-entry_time']

    def __str__(self):
        return f"{self.name} → Flat {self.flat} ({self.status})"
