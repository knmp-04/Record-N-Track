from decimal import Decimal
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render,HttpResponse,redirect
from login.models import Notification, sign
from login.models import User
from django.db.models import Sum
from modules.models import income, expense, investment, fgoal, budget, insu
from django.db.models.functions import TruncMonth

from django.core.serializers.json import DjangoJSONEncoder
import json

from django.contrib.auth.hashers import make_password, check_password
from django.contrib import messages
from django.contrib.auth import authenticate
from django.utils import timezone

from django.contrib.auth import authenticate, login as auth_login

from django.contrib.auth import logout as auth_logout

from login import models
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from .models import Notification
from django.db.models import Q
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm

def change_password(request):
    user = request.session.get("user_id")# Get the logged-in user

    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        # Check if the current password is correct
        if not check_password(current_password, user.password):
            messages.error(request, "Current password is incorrect.")
            return redirect('change_password')

        # Validate new password and confirm password
        if new_password != confirm_password:
            messages.error(request, "New password and confirm password do not match.")
            return redirect('change_password')

        if len(new_password) < 6:
            messages.error(request, "New password must be at least 6 characters long.")
            return redirect('change_password')

        # Save the new password
        user.set_password(new_password)
        user.save()

        # Keep the user logged in after password change
        update_session_auth_hash(request, user)

        messages.success(request, "Your password has been successfully updated!")
        return redirect('dashboard')  # Redirect to dashboard or another page


    return render(request, 'change_password.html')

def forgot_password(request):
    if request.method == 'POST':
        # Step 1: Email Verification
        if 'email' in request.POST:
            email = request.POST['email']
            try:
                # Check if the email exists in the User model
                user = sign.objects.get(email=email)
                request.session['reset_email'] = email  # Store email in session for the next step
                return render(request, 'forgot_password.html', {'email_verification': email})
            except sign.DoesNotExist:
                messages.error(request, "Email not found.")
                return render(request, 'forgot_password.html', {'error': 'Email not registered.'})
        
        # Step 2: Password Reset
        elif 'new_password' in request.POST and 'confirm_password' in request.POST:
            new_password = request.POST['new_password']
            confirm_password = request.POST['confirm_password']
            email = request.session.get('reset_email')
            
            if not email:
                return redirect('modules:forgot_password')
            
            if new_password != confirm_password:
                return render(request, 'forgot_password.html', {'email_verification': email, 'error': 'Passwords do not match.'})
            
            try:
                user = sign.objects.get(email=email)
                # Hashing the new password for security
                user.password = make_password(new_password)
                user.save()
                
                # Clear session data to avoid reuse
                request.session.flush()
                
                messages.success(request, "Password reset successful. Please log in with your new password.")
                return redirect('login:login')  # Redirect to the login page
            except sign.DoesNotExist:
                return render(request, 'forgot_password.html', {'error': 'An error occurred. Please try again.'})
    
    return render(request, 'forgot_password.html')


# Create your views here.
def getstarted(request):
  return render(request, 'getstarted.html')


def dashboard(request):
    user_id = request.session.get("user_id") # Get the logged-in user

    # Filter data for logged-in user only
    incomes = income.objects.filter(user_id=user_id)
    expenses = expense.objects.filter(user_id=user_id)
    investments = investment.objects.filter(user_id=user_id)
    budgets = budget.objects.filter(user_id=user_id)
    goals = fgoal.objects.filter(user_id=user_id)
    insurances = insu.objects.filter(user_id=user_id)

# Get Monthly Income Data
    income_data = income.objects.filter(user_id=user_id).annotate(month=TruncMonth('date')).values('month').annotate(total=Sum('amount')).order_by('month')

    # Get Monthly Expense Data
    expense_data = expense.objects.filter(user_id=user_id).annotate(month=TruncMonth('date')).values('month').annotate(total=Sum('amount')).order_by('month')
# Extract Labels and Data for Chart.js
    labels = [item['month'].strftime('%b %Y') for item in income_data]
    income_values = [item['total'] for item in income_data]
    expense_values = [item['total'] for item in expense_data]

    # Aggregate user-specific income and expense totals
    total_income = income.objects.filter(user_id=user_id).aggregate(Sum('amount'))['amount__sum'] or 0.00
    total_expense = expense.objects.filter(user_id=user_id).aggregate(Sum('amount'))['amount__sum'] or 0.00
    total_income = Decimal(total_income)  # Ensure it's Decimal
    total_expense = Decimal(total_expense)
    balance = total_income - total_expense 
    
     # Avoid division by zero errors
    if total_income > 0:
        income_percentage = 100  # Full bar since it's the base reference
        expense_percentage = (total_expense / total_income) * 100
        balance_percentage = (balance / total_income) * 100 if balance > 0 else 0
    else:
        income_percentage = expense_percentage = balance_percentage = 0  # No progress if no income

    context = {
       "incomes": incomes,
        "expenses": expenses,
        "investments": investments,
        "budgets": budgets,
        "goals": goals,
        "insurances": insurances,
       'labels': json.dumps(labels, cls=DjangoJSONEncoder),
        'income_values': json.dumps(income_values, cls=DjangoJSONEncoder),
        'expense_values': json.dumps(expense_values, cls=DjangoJSONEncoder),
        'total_income': total_income,
        'total_expense': total_expense,
       'balance': balance,
       'income_percentage': income_percentage,
        'expense_percentage': expense_percentage,
        'balance_percentage': balance_percentage,
        'user_email': request.session.get('email'),
    }
    print("YOU are ", request.session.get('email'))
  
    return render(request, "dashboard.html",context)
    
def get_summary_data(request):
    total_income = income.objects.aggregate(Sum('amount'))['amount__sum'] or 0.00
    total_expense = expense.objects.aggregate(Sum('amount'))['amount__sum'] or 0.00
    balance = total_income - total_expense
    
    return JsonResponse({
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance
    })
    

def login(request):
    if request.method == "POST":
        name = request.POST.get('name')  
        password = request.POST.get('password')   

        # Check if the user is a superuser (admin)
        admin_user = authenticate(request, username=name, password=password)
        if admin_user is not None and admin_user.is_superuser:
            request.session.flush()  #  Clear old session
            auth_login(request, admin_user)
            admin_user.last_login = timezone.now()  # Update the last login for admin
            admin_user.save()
            return redirect("login:admin_dashboard")  # Redirect to the admin dashboard
        
        #  Check if a regular user exists
        try:
            user = sign.objects.get(full_name=name)
        except sign.DoesNotExist:
            return HttpResponse("Invalid Username or Password. Please try again or sign up.")

        #  Verify password using `check_password()`
        if check_password(password, user.password):
            request.session.flush()  #  Clear old session
            # Save session for user login
            request.session['user_id'] = user.user_id
            request.session['email'] = user.email
            
            # Update last login time
            user.last_login = timezone.now()
            user.save()
       
            return redirect("login:dashboard")  # Redirect to user dashboard

        return HttpResponse("Invalid Username or Password. Please try again or sign up.")
                   
    return render(request, 'login.html')


def signup(request):
  if request.method =="POST":
    full_name = request.POST.get('full_name') 
    email = request.POST.get('email')  
    password = request.POST.get('password')  
    cpassword = request.POST.get('cpassword')   
                    
    if password != cpassword:
      return HttpResponse("Passwords do not match!")
    
       # Check if the user already exists
    if sign.objects.filter(email=email).exists():
            return HttpResponse("Email already exists. Please log in.")

        # Hash the password before saving
    hashed_password = make_password(password)
    user = sign.objects.create(full_name=full_name, email=email, password=hashed_password)
   
   
        #  Clear old session data before starting a new session
    request.session.flush()
   
        #  Start a new session for the user
    request.session['user_id'] = user.user_id
    request.session['email'] = user.email

    return redirect("login:dashboard") 
  return render(request, 'signup.html')


def logout(request):
  auth_logout(request) 
  return render(request, 'logout.html')


def addincome(request):
  return render(request, 'addincome.html')
        
      
def addfilterincome(request):
  return render(request, 'addfilterincome.html')

#expenses
def expenses(request):
  return render(request, 'expenses.html')

def addexpense(request):
  return render(request, 'addexpense.html')

def addfilter(request):
  return render(request, 'addfilter.html')


def addivst(request):
  return render(request, 'addivst.html')

def addfilterivst(request):
  return render(request, 'addfilterivst.html')

def tax(request):
  return render(request, 'tax.html')

def calculator(request):
  incomes = income.objects.values('date').annotate(total_income=Sum('amount'))
  expenses = expense.objects.values('date').annotate(total_expense=Sum('amount'))

  income_data = {item['date'].strftime('%Y-%m-%d'): item['total_income'] for item in incomes}
  expense_data = {item['date'].strftime('%Y-%m-%d'): item['total_expense'] for item in expenses}

  context = {
        'income_data': income_data,
        'expense_data': expense_data
  }
  return render(request, 'calculator.html', context)

def sip_calculator(request):
    if request.method == 'POST':
        sip_amount = float(request.POST.get('sip_amount', 0))
        annual_rate = float(request.POST.get('annual_rate', 0))
        years = int(request.POST.get('years', 0))

        # Calculations
        r = annual_rate / 12 / 100
        n = years * 12
        
        # SIP Future Value Formula
        future_value = sip_amount * (((1 + r)**n - 1) / r) * (1 + r)
        total_investment = sip_amount * n
        total_gain = future_value - total_investment

        return JsonResponse({
            'future_value': round(future_value, 2),
            'total_investment': round(total_investment, 2),
            'total_gain': round(total_gain, 2)
        })
    
    return render(request, 'sip_calculator.html')

def emi_calculator(request):
  return render(request, 'emi_calculator.html')

def calendar(request):
  return render(request, 'calendar.html')

def settings(request):
  return render(request, 'settings.html')

def notifications(request):
    user_id = request.session.get("user_id")  # Get logged-in user's ID

    if not user_id:
        return redirect("login:login")  # Redirect if not logged in

    user = sign.objects.get(user_id=user_id)  

    # Fetch notifications for the user and global notifications
    notifications = Notification.objects.filter(Q(user=user) | Q(is_global=True)).order_by("-created_at")
    
    context = {
        "notifications": notifications,
    }
    return render(request, "notifications.html", context)

def mark_notification_read(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id)
    notification.is_read = True
    notification.save()
    return redirect("login:notifications")  # Redirect to notifications page

def send_notification(request):
    if request.method == "POST":
        message = request.POST.get("message")
        is_global = request.POST.get("is_global") == "on"  # Checkbox for global messages

        if not message:
            messages.error(request, "Message cannot be empty.")
            return redirect("login:send_notification")  # Ensure this name exists in urls.py

        if is_global:
            # Send notification to all users
            Notification.objects.create(message=message, is_global=True)
        else:
            users = sign.objects.all()  # Fetch all registered users
            for user in users:
                Notification.objects.create(user=user, message=message, is_global=False)

        messages.success(request, "Notification sent successfully!")
        return redirect("login:send_notification")  # Redirect to the same page

    return render(request, "admin_notification.html")


def profile(request):
  user_id = request.session.get("user_id")  # Get logged-in user's ID from session
    
  if not user_id:
        return redirect("login:login")  # Redirect to login if not authenticated

  user = sign.objects.get(user_id=user_id)  # Fetch user data from sign model

  if request.method == "POST":
        user.full_name = request.POST.get("username")
        user.email = request.POST.get("email")
        user.save()
        return redirect("login:profile")  # Refresh page after saving

  context = {"user": user}  
  return render(request, 'profile.html', context)


def admin_dashboard(request):
  users = sign.objects.all()
  inc = income.objects.all()
  ex = expense.objects.all()
  invst = investment.objects.all()
  context = {
        'total_users': users.count(),
        'total_income': inc.count(),   # Replace with dynamic data
        'total_expenses': ex.count(),  # Replace with dynamic data
        'total_investments': invst.count(),  # Replace with dynamic data
        'users': users,
    }
    
  return render(request, 'admin_dashboard.html', context)

# Display all users
def manage_users(request):
    users = sign.objects.all()
    return render(request, 'manage_users.html', {'users': users})

# Add a new user
def add_user(request):
    if request.method == "POST":
        full_name = request.POST['full_name']
        email = request.POST['email']
        password = request.POST['password']

        sign.objects.create(full_name=full_name, email=email, password=password)
        return redirect('login:manage_users')

    return HttpResponse("Invalid request")

# Update existing user
def update_user(request, user_id):
    if request.method == "POST":
        user = get_object_or_404(sign, user_id=user_id)
        user.full_name = request.POST['full_name']
        user.email = request.POST['email']
        user.save()
        return redirect('login:manage_users')

    return HttpResponse("Invalid request")

# Delete a user
def delete_user(request, user_id):
    if request.method == "POST":
        user = get_object_or_404(sign, user_id=user_id)
        user.delete()
        return redirect('login:manage_users')

    return HttpResponse("Invalid request")
  
def admin_income(request):
    incomes = income.objects.all()  # Fetch all income records
    return render(request, 'admin_income.html', {'incomes': incomes})
  
def admin_expense(request):
    ex = expense.objects.all()  # Fetch all income records
 
    return render(request, 'admin_expense.html', {'expenses': ex})

def admin_investment(request):
    ivst = investment.objects.all()
    return render(request, 'admin_investment.html', {'ivst': ivst})
  
def admin_goal(request):
    goal = fgoal.objects.all()
    return render(request, 'admin_goal.html', {'goal': goal})

def admin_budget(request):
    budgets = budget.objects.all()
    return render(request, 'admin_budget.html', {'budgets': budgets})
  
def admin_insurance(request):
    insurances = insu.objects.all()  # Get all insurance records

    return render(request, 'admin_insurance.html', {'insurances': insurances})
  
def admin_data(request):
    return render(request, 'admin_data.html')