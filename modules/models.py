from django.db import models
from login.models import User


# Create your models here.
class income(models.Model):
    income_id = models.AutoField(primary_key=True)
    date = models.DateField()
    category = models.CharField(max_length=255)
    subcategory = models.CharField(max_length=255, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    comment = models.TextField(blank=True, null=True)
    user_id = models.ForeignKey(User, on_delete=models.CASCADE, null=True) 
    
class expense(models.Model):
    id = models.AutoField(primary_key=True)
    date = models.DateField()
    category = models.CharField(max_length=255)
    subcategory = models.CharField(max_length=255, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    comment = models.TextField(blank=True, null=True)
    user_id = models.ForeignKey(User, on_delete=models.CASCADE, null=True) 
    
class investment(models.Model):
    ivst_id = models.AutoField(primary_key=True)
    start_date = models.DateField()
    maturity_date = models.DateField()
    category = models.CharField(max_length=255)
    subcategory = models.CharField(max_length=255, blank=True, null=True)
    quantity = models.PositiveIntegerField()
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    comment = models.TextField(blank=True, null=True)
    user_id = models.ForeignKey(User, on_delete=models.CASCADE, null=True) 
    
class fgoal(models.Model):
    goal_id = models.AutoField(primary_key=True)
    set_date = models.DateField()
    goal_name = models.CharField(max_length=100)
    total_amount_needed = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    current_savings = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    remaining_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    target_date = models.DateField()
    priority = models.CharField(max_length=10, choices=[('High', 'High'), ('Medium', 'Medium'), ('Low', 'Low')])
    comment = models.TextField(blank=True, null=True)
    user_id = models.ForeignKey(User, on_delete=models.CASCADE, null=True) 
    
class budget(models.Model):
    budget_id = models.AutoField(primary_key=True)
    set_date = models.DateField()
    category = models.CharField(max_length=100)
    limit = models.DecimalField(max_digits=10, decimal_places=2)
    frequency = models.CharField(max_length=10, choices=[('Monthly', 'Monthly'),('Yearly', 'Yearly')], default='Monthly')
    comment = models.TextField(blank=True, null=True)
    user_id = models.ForeignKey(User, on_delete=models.CASCADE, null=True) 
             
class insu(models.Model):
    insu_id = models.AutoField(primary_key=True)
    policy_name = models.CharField(max_length=100)
    policy_type = models.CharField(max_length=100)
    provider = models.CharField(max_length=100)
    policy_no = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    premium_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_frequency = models.CharField(max_length=15, choices=[('Monthly', 'Monthly'),('Quarterly', 'Quarterly'),('Half_Yearly', 'Half Yearly'),('Yearly', 'Yearly')], default='Monthly')
    coverage_amount = models.DecimalField(max_digits=10, decimal_places=2)
    comment = models.TextField(blank=True, null=True)
    user_id = models.ForeignKey(User, on_delete=models.CASCADE, null=True) 