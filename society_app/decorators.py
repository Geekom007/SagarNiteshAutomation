"""
SAGAR NITESH AUTOMATIONS — Role-Based Access Decorators
"""

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def admin_required(view_func):
    """Restrict view to admin users only."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'admin':
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def resident_required(view_func):
    """Restrict view to resident users only."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'resident':
            messages.error(request, 'Access denied. Resident access required.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def security_required(view_func):
    """Restrict view to security guard users only."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'security':
            messages.error(request, 'Access denied. Security access required.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_or_security_required(view_func):
    """Allow admin and security users."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role not in ('admin', 'security'):
            messages.error(request, 'Access denied.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper
