from django.db import models

class Bank(models.Model):
    bank_id = models.CharField(max_length=50, unique=True)
    bank_name = models.CharField(max_length=255)
    bank_code = models.CharField(max_length=50)
    bank_email = models.EmailField()
    bank_contact = models.CharField(max_length=20)
    bank_address = models.TextField()
    bank_username = models.CharField(max_length=150, unique=True, null=True, blank=True)
    bank_password = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.bank_name
    
    
class Auditor(models.Model):
    bank = models.ForeignKey('Bank', on_delete=models.CASCADE, related_name='auditors', null=True, blank=True)
    auditor_id = models.CharField(max_length=50, unique=True)
    auditor_name = models.CharField(max_length=255)
    auditor_designation = models.CharField(max_length=100)
    auditor_email = models.EmailField(unique=True)
    auditor_username = models.CharField(max_length=100, unique=True)
    auditor_password = models.CharField(max_length=255) # In production, use hashed passwords
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.auditor_name} ({self.auditor_id})"


class Vendor(models.Model):
    vendor_name = models.CharField(max_length=255)
    vendor_email = models.EmailField(unique=True)
    vendor_contactno = models.CharField(max_length=15)
    vendor_gstno = models.CharField(max_length=15, unique=True)
    vendor_bankaccno = models.CharField(max_length=20)
    vendor_ifsccode = models.CharField(max_length=11)
    vendor_address = models.TextField()
    vendor_username = models.CharField(max_length=100, unique=True)
    vendor_password = models.CharField(max_length=255) # In production, use make_password
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.vendor_name
    
    
class Organization(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    contact_no = models.CharField(max_length=20)
    org_type = models.CharField(max_length=50)
    address = models.TextField()
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=255)  # In a real app, use Django's User model or hash this

    def __str__(self):
        return self.name
    

import os

class PurchaseOrder(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    bank = models.ForeignKey(Bank, on_delete=models.CASCADE)
    equipment_name = models.CharField(max_length=255)
    equipment_price = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    
    # NEW FIELDS
    po_pdf = models.FileField(upload_to='purchase_orders/pdfs/', null=True, blank=True)
    is_shared_with_bank = models.BooleanField(default=False)

    def __str__(self):
        return f"PO-{self.id} for {self.equipment_name}"
    
class Invoice(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
    ]
    
    purchase_order = models.OneToOneField(PurchaseOrder, on_delete=models.CASCADE, related_name='invoice')
    equipment_name = models.CharField(max_length=255)
    equipment_price = models.DecimalField(max_digits=12, decimal_places=2)
    invoice_number = models.CharField(max_length=100, unique=True)
    invoice_pdf = models.FileField(upload_to='invoices/pdfs/', null=True, blank=True)
    is_shared = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending') # Added this
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.status}"