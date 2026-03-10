"""
SAGAR NITESH AUTOMATIONS — Django Admin Configuration
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Flat, Maintenance, Complaint, Notice, Visitor


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display  = ['username', 'email', 'role', 'phone', 'flat', 'is_active']
    list_filter   = ['role', 'is_active']
    search_fields = ['username', 'email', 'flat']
    fieldsets     = UserAdmin.fieldsets + (
        ('Society Info', {'fields': ('role', 'phone', 'flat')}),
    )


@admin.register(Flat)
class FlatAdmin(admin.ModelAdmin):
    list_display  = ['flat_number', 'block', 'floor', 'flat_type', 'owner', 'is_occupied']
    list_filter   = ['block', 'is_occupied', 'flat_type']
    search_fields = ['flat_number']


@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    list_display  = ['flat', 'month', 'year', 'amount', 'status', 'payment_date']
    list_filter   = ['status', 'month', 'year']
    search_fields = ['flat__flat_number']


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display  = ['title', 'resident', 'flat', 'category', 'status', 'created_at']
    list_filter   = ['status', 'category']
    search_fields = ['title', 'resident__username']


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display  = ['title', 'priority', 'created_by', 'created_at']
    list_filter   = ['priority']


@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display  = ['name', 'phone', 'flat', 'entry_time', 'exit_time', 'status']
    list_filter   = ['status']
    search_fields = ['name', 'flat', 'phone']
