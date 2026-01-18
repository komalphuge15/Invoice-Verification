from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import logout
from .models import Bank, Auditor, Vendor, Organization, PurchaseOrder, Invoice
import requests
import re
from django.http import JsonResponse
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
import pdfplumber
from django.core.mail import send_mail
from django.conf import settings
import io
from django.core.files.base import ContentFile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


def websiteindex(request):
    return render(request,'websiteindex.html')


def system_login(request):
    if request.method == 'POST':
        u_name = request.POST.get('username')
        p_word = request.POST.get('password')

        # 1. Check for Super-Admin
        if u_name == "admin" and p_word == "Pass@123":
            request.session['user_role'] = 'admin'
            return redirect('dashboard') 

        # 2. Check for Bank Login
        try:
            bank_user = Bank.objects.get(bank_username=u_name, bank_password=p_word)
            request.session['bank_id'] = bank_user.bank_id
            request.session['user_role'] = 'bank'
            messages.success(request, f"Welcome Bank Admin: {bank_user.bank_name}")
            return redirect('bank_dashboard')
        except Bank.DoesNotExist:
            pass 

        # 3. Check for Auditor Login
        try:
            auditor_user = Auditor.objects.get(auditor_username=u_name, auditor_password=p_word)
            request.session['auditor_id'] = auditor_user.auditor_id
            request.session['user_role'] = 'auditor'
            messages.success(request, f"Welcome Auditor: {auditor_user.auditor_name}")
            return redirect('auditor_dashboard')
        except Auditor.DoesNotExist:
            pass

        # 4. Check for Vendor Login
        try:
            vendor_user = Vendor.objects.get(vendor_username=u_name, vendor_password=p_word)
            request.session['vendor_id'] = vendor_user.id 
            request.session['user_role'] = 'vendor'
            request.session['vendor_name'] = vendor_user.vendor_name
            messages.success(request, f"Welcome Vendor: {vendor_user.vendor_name}")
            return redirect('vendor_dashboard')
        except Vendor.DoesNotExist:
            pass

        # 5. Check for Organization Login (NEW LOGIC)
        try:
            # Querying the Organization model based on fields in your registration code
            org_user = Organization.objects.get(username=u_name, password=p_word)
            
            # Setting session variables
            request.session['org_id'] = org_user.id 
            request.session['user_role'] = 'organization'
            request.session['org_name'] = org_user.name
            
            messages.success(request, f"Welcome Organization: {org_user.name}")
            return redirect('organization_dashboard')
        except Organization.DoesNotExist:
            pass

        # If none of the above match
        messages.error(request, "Invalid Username or Password")
        return render(request, 'system_login.html')

    return render(request, 'system_login.html')


def admin_logout(request):
    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect('/')


def dashboard(request):
    # Perform counts for each model
    total_banks = Bank.objects.count()
    total_organizations = Organization.objects.count()
    total_vendors = Vendor.objects.count()

    # Pass the counts to the template context
    context = {
        'total_banks': total_banks,
        'total_organizations': total_organizations,
        'total_vendors': total_vendors,
    }
    
    return render(request, 'dashboard.html', context)

def add_bank(request):
    banks = Bank.objects.all().order_by('-id')
    if request.method == 'POST':
        # 1. Capture Data
        bank_id = request.POST.get('bank_id', '').strip()
        bank_name = request.POST.get('bank_name', '').strip()
        bank_code = request.POST.get('bank_code', '').strip()
        bank_email = request.POST.get('bank_email', '').strip()
        bank_contact = request.POST.get('bank_contact', '').strip()
        bank_address = request.POST.get('bank_address', '').strip()
        # New Fields
        bank_username = request.POST.get('bank_username', '').strip()
        bank_password = request.POST.get('bank_password', '').strip()

        # 2. Server-side Validation
        errors = False
        if not all([bank_id, bank_name, bank_code, bank_email, bank_contact, bank_address, bank_username, bank_password]):
            messages.error(request, "All fields marked with * are required.")
            errors = True
        
        if Bank.objects.filter(bank_id=bank_id).exists():
            messages.warning(request, f"Bank ID {bank_id} is already registered.")
            errors = True

        if len(bank_contact) != 10:
            messages.error(request, "Contact number must be exactly 10 digits.")
            errors = True

        # 3. Save to Database
        if not errors:
            try:
                Bank.objects.create(
                    bank_id=bank_id,
                    bank_name=bank_name,
                    bank_code=bank_code,
                    bank_email=bank_email,
                    bank_contact=bank_contact,
                    bank_address=bank_address,
                    bank_username=bank_username,
                    bank_password=bank_password  # Note: Consider hashing this in production
                )
                messages.success(request, f"{bank_name} Bank registered successfully!")
                return redirect('add_bank') 
            except Exception as e:
                messages.error(request, f"An error occurred: {e}")

    return render(request, 'add_bank.html', {'banks': banks})


def edit_bank(request, pk):
    bank = get_object_or_404(Bank, pk=pk)
    if request.method == 'POST':
        bank.bank_name = request.POST.get('bank_name')
        bank.bank_code = request.POST.get('bank_code')
        bank.bank_email = request.POST.get('bank_email')
        bank.bank_contact = request.POST.get('bank_contact')
        bank.bank_address = request.POST.get('bank_address')
        bank.bank_username = request.POST.get('bank_username')
        
        # Only update password if a new one is provided
        new_password = request.POST.get('bank_password')
        if new_password:
            bank.bank_password = new_password
            
        bank.save()
        messages.success(request, "Bank details updated successfully!")
    return redirect('add_bank')


def delete_bank(request, pk):
    bank = get_object_or_404(Bank, pk=pk)
    bank_name = bank.bank_name
    bank.delete()
    messages.success(request, f"{bank_name} Bank has been deleted.")
    return redirect('add_bank')
