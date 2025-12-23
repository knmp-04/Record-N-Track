from django.contrib import admin
from login.models import User
from login.models import sign
from login.models import Notification


class NotificationAdmin(admin.ModelAdmin):
    list_display = ('message', 'created_at')  # Customize the display
    search_fields = ['message']  # Add search functionality
    list_filter = ('created_at',)  # Add filter by date


admin.site.register(User)
admin.site.register(sign)
admin.site.register(Notification, NotificationAdmin)  # ✅ Corrected