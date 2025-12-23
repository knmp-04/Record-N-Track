from django.db import models
from django.contrib.auth.models import User
from django.utils.timezone import now
from django.contrib import admin
      
class sign(models.Model):
    user_id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)  

class User(models.Model):
    user_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    updated_at = models.DateTimeField(auto_now=True)  
    sign = models.ForeignKey(sign, on_delete=models.CASCADE, null=True, blank=True)  
    
class Notification(models.Model):
    user = models.ForeignKey("sign", on_delete=models.CASCADE, null=True, blank=True)  
    message = models.TextField()
    created_at = models.DateTimeField(default=now)
    is_read = models.BooleanField(default=False)
    is_global = models.BooleanField(default=False)  # If True, visible to all users

    def __str__(self):
        if self.is_global:
            return f"Global Notification - {self.message[:20]}"
        return f"Notification for {self.user.full_name} - {self.message[:20]}"
    
