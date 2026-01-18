from django.contrib import admin
from .models import Bank, Auditor, Vendor, Organization, PurchaseOrder, Invoice

admin.site.register(Bank)
admin.site.register(Auditor)
admin.site.register(Vendor)
admin.site.register(Organization)
admin.site.register(PurchaseOrder)
admin.site.register(Invoice)