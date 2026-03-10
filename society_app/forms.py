"""
SAGAR NITESH AUTOMATIONS — Forms
All forms for Society Management System
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Flat, Maintenance, Complaint, Notice, Visitor


# ─────────────────────────────────────────────
# AUTH FORMS
# ─────────────────────────────────────────────
class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Username',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Password',
        })
    )


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':'First Name'}))
    last_name  = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Last Name'}))
    email      = forms.EmailField(widget=forms.EmailInput(attrs={'class':'form-control','placeholder':'Email'}))
    phone      = forms.CharField(max_length=15, widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Phone Number'}))
    role       = forms.ChoiceField(
        choices=[('resident','Resident'), ('security','Security Guard')],
        widget=forms.Select(attrs={'class':'form-select'})
    )
    flat       = forms.CharField(required=False, widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Flat Number (e.g. A-101)'}))

    class Meta:
        model = User
        fields = ['username','first_name','last_name','email','phone','role','flat','password1','password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class':'form-control','placeholder':'Username'})
        self.fields['password1'].widget.attrs.update({'class':'form-control','placeholder':'Password'})
        self.fields['password2'].widget.attrs.update({'class':'form-control','placeholder':'Confirm Password'})


# ─────────────────────────────────────────────
# USER / PROFILE FORM
# ─────────────────────────────────────────────
class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name','last_name','email','phone','flat']
        widgets = {
            'first_name': forms.TextInput(attrs={'class':'form-control'}),
            'last_name':  forms.TextInput(attrs={'class':'form-control'}),
            'email':      forms.EmailInput(attrs={'class':'form-control'}),
            'phone':      forms.TextInput(attrs={'class':'form-control'}),
            'flat':       forms.TextInput(attrs={'class':'form-control'}),
        }


class UserAdminForm(forms.ModelForm):
    """Admin form for creating/editing users."""
    class Meta:
        model = User
        fields = ['username','first_name','last_name','email','phone','role','flat','is_active']
        widgets = {f: forms.TextInput(attrs={'class':'form-control'}) for f in ['username','first_name','last_name','email','phone','flat']}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['role'].widget  = forms.Select(choices=User.ROLE_CHOICES, attrs={'class':'form-select'})
        self.fields['is_active'].widget = forms.CheckboxInput(attrs={'class':'form-check-input'})


# ─────────────────────────────────────────────
# FLAT FORM
# ─────────────────────────────────────────────
class FlatForm(forms.ModelForm):
    class Meta:
        model = Flat
        fields = ['flat_number','block','floor','flat_type','area','owner','is_occupied']
        widgets = {
            'flat_number': forms.TextInput(attrs={'class':'form-control','placeholder':'e.g. A-101'}),
            'block':       forms.Select(attrs={'class':'form-select'}),
            'floor':       forms.NumberInput(attrs={'class':'form-control','min':1}),
            'flat_type':   forms.Select(attrs={'class':'form-select'}),
            'area':        forms.TextInput(attrs={'class':'form-control','placeholder':'e.g. 1200 sqft'}),
            'owner':       forms.Select(attrs={'class':'form-select'}),
            'is_occupied': forms.CheckboxInput(attrs={'class':'form-check-input'}),
        }


# ─────────────────────────────────────────────
# MAINTENANCE FORM
# ─────────────────────────────────────────────
class MaintenanceForm(forms.ModelForm):
    class Meta:
        model = Maintenance
        fields = ['flat','resident','amount','month','year','status','payment_date']
        widgets = {
            'flat':         forms.Select(attrs={'class':'form-select'}),
            'resident':     forms.Select(attrs={'class':'form-select'}),
            'amount':       forms.NumberInput(attrs={'class':'form-control','step':'0.01'}),
            'month':        forms.Select(attrs={'class':'form-select'}),
            'year':         forms.NumberInput(attrs={'class':'form-control','min':2020,'max':2099}),
            'status':       forms.Select(attrs={'class':'form-select'}),
            'payment_date': forms.DateInput(attrs={'class':'form-control','type':'date'}),
        }


# ─────────────────────────────────────────────
# COMPLAINT FORMS
# ─────────────────────────────────────────────
class ComplaintForm(forms.ModelForm):
    """Form for residents to submit complaints."""
    class Meta:
        model = Complaint
        fields = ['title','category','description']
        widgets = {
            'title':       forms.TextInput(attrs={'class':'form-control','placeholder':'Brief complaint title'}),
            'category':    forms.Select(attrs={'class':'form-select'}),
            'description': forms.Textarea(attrs={'class':'form-control','rows':4,'placeholder':'Describe the issue in detail...'}),
        }


class ComplaintUpdateForm(forms.ModelForm):
    """Admin form to update complaint status and add notes."""
    class Meta:
        model = Complaint
        fields = ['status','admin_note']
        widgets = {
            'status':     forms.Select(attrs={'class':'form-select'}),
            'admin_note': forms.Textarea(attrs={'class':'form-control','rows':3,'placeholder':'Add admin note/response...'}),
        }


# ─────────────────────────────────────────────
# NOTICE FORM
# ─────────────────────────────────────────────
class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        fields = ['title','priority','description']
        widgets = {
            'title':       forms.TextInput(attrs={'class':'form-control','placeholder':'Notice title'}),
            'priority':    forms.Select(attrs={'class':'form-select'}),
            'description': forms.Textarea(attrs={'class':'form-control','rows':5,'placeholder':'Notice content...'}),
        }


# ─────────────────────────────────────────────
# VISITOR FORM
# ─────────────────────────────────────────────
class VisitorForm(forms.ModelForm):
    """Security guard form to register visitor entry."""
    class Meta:
        model = Visitor
        fields = ['name','phone','flat','vehicle_number','purpose']
        widgets = {
            'name':           forms.TextInput(attrs={'class':'form-control','placeholder':'Visitor full name'}),
            'phone':          forms.TextInput(attrs={'class':'form-control','placeholder':'Phone number'}),
            'flat':           forms.TextInput(attrs={'class':'form-control','placeholder':'Flat to visit (e.g. A-101)'}),
            'vehicle_number': forms.TextInput(attrs={'class':'form-control','placeholder':'Vehicle number (optional)'}),
            'purpose':        forms.TextInput(attrs={'class':'form-control','placeholder':'Purpose of visit'}),
        }
