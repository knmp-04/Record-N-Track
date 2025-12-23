from django.shortcuts import render, redirect, HttpResponse, get_object_or_404
from modules.models import income
from modules.models import expense
from modules.models import investment
from modules.models import fgoal
from modules.models import budget
from modules.models import insu
from login.models import User
from login.models import sign
from login.models import Notification
from django.db.models import Sum
from django.contrib import messages

# Create your views here.

def inco(request):
    user_id = request.session.get("user_id")
    
    if not user_id:
        return redirect("login:login")  # Redirect if not logged in
    
    incomes = income.objects.filter(user_id=user_id)  # Filter by logged-in user

    # Get filter parameters from GET request
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    category = request.GET.get('category')
    min_amount = request.GET.get('min_amount')
    max_amount = request.GET.get('max_amount')

    # Apply filters
    if start_date:
        incomes = incomes.filter(date__gte=start_date)
    if end_date:
        incomes = incomes.filter(date__lte=end_date)
    if category:
        incomes = incomes.filter(category=category)
    if min_amount:
        incomes = incomes.filter(amount__gte=min_amount)
    if max_amount:
        incomes = incomes.filter(amount__lte=max_amount)
                   
        # Calculate total amount
    total_amount = incomes.aggregate(Sum('amount'))['amount__sum'] or 0.00
    
    context = {
      'incomes':incomes,
      'total_amount': total_amount
    }
    return render(request, 'income.html', context)

def addincome(request):
    
  if request.method == "POST":
    user_id = request.session.get("user_id")  # Get logged-in user ID

    if not user_id:
            return redirect("login:login")  # Redirect if no user is logged in

    try:
            user = User.objects.get(user_id=user_id)  # Get the actual User instance
    except User.DoesNotExist:
            return HttpResponse("User not found. Please log in again.")  # Handle invalid users

    date = request.POST.get('date')
    category = request.POST.get('category')
    subcategory = request.POST.get('subcategory')
    amount = request.POST.get('amount')
    comment = request.POST.get('comment')
   
        # Create a new income entry with user_id
    inc = income.objects.create(
            user_id=user,  # Associate income with the logged-in user
            date=date,
            category=category,
            subcategory=subcategory,
            amount=amount,
            comment=comment
    )  
    inc.save()
    
   # Redirect to the income page after successful addition
    return redirect('modules:income')
  return render (request, 'addincome.html')
        
def addfilterincome(request):
    user_id = request.session.get("user_id")  # Get the logged-in user ID
    
    if not user_id:
        return redirect("login:login")  # Redirect if user is not logged in
    
    #  Fetch distinct categories belonging to the logged-in user
    categories = income.objects.filter(user_id=user_id).values_list('category', flat=True).distinct()

    context = {
        'categories': categories,
    }
    return render(request, 'addfilterincome.html', context)


def delete_income(request, income_id):
    inc = income.objects.get(income_id=income_id)
    inc.delete()
    return redirect('modules:income')


def expenses(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login:login")
# Fetch all expenses for the user
    expenses = expense.objects.filter(user_id=user_id).order_by("category", "date")   

    # Get filter parameters from GET request
    category = request.GET.get('category')
    subcategory = request.GET.get('subcategory')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    min_amount = request.GET.get('min_amount')
    max_amount = request.GET.get('max_amount')

    if category:
        expenses = expenses.filter(category=category)
    if subcategory:
        expenses = expenses.filter(subcategory=subcategory)
    if start_date:
        expenses = expenses.filter(date__gte=start_date)
    if end_date:
        expenses = expenses.filter(date__lte=end_date)
    if min_amount:
        expenses = expenses.filter(amount__gte=min_amount)
    if max_amount:
        expenses = expenses.filter(amount__lte=max_amount)

    # Calculate the total amount of expenses
    total_amount = expenses.aggregate(Sum('amount'))['amount__sum'] or 0.00
   

    # Get budget limits for each category
    budgets = budget.objects.filter(user_id=user_id)

   # Create a dictionary {category: budget_limit}
    budget_dict = {budget.category: budget.limit for budget in budgets}

    # Calculate total expense per category
    total_expense_per_category = (
        expense.objects.filter(user_id=user_id)
        .values("category")
        .annotate(total_spent=Sum("amount"))
    )

    # Convert total expenses to a dictionary {category: total_expense}
    total_expense_dict = {entry["category"]: entry["total_spent"] for entry in total_expense_per_category}

    # Identify categories that exceed their budget
    exceeded_categories = [
        category for category in total_expense_dict 
        if total_expense_dict[category] > budget_dict.get(category, float('inf'))
    ]

    # Sort expenses so that categories exceeding budget appear first
    sorted_expenses = sorted(
        expenses, 
        key=lambda x: (x.category in exceeded_categories, x.category, x.date), 
        reverse=True  # Exceeded categories come first
    )

    context = {
        'expenses': sorted_expenses,
        "exceeded_categories": exceeded_categories,
        "total_expense_dict": total_expense_dict,    
        'total_amount': total_amount,
        "budget_dict": budget_dict,
    }
    return render(request, 'expenses.html', context)

def addexpense(request):
    if request.method == "POST":
        user_id = request.session.get("user_id")  # Retrieve the logged-in user ID from session

        if not user_id:
            return redirect("login:login")  # Redirect to login if not logged in

        try:
            user = User.objects.get(user_id=user_id)  # Fetch the user using user_id
        except sign.DoesNotExist:
            return HttpResponse("User not found. Please log in again.")  # Handle missing user

        date = request.POST.get('date')
        category = request.POST.get('category')
        subcategory = request.POST.get('subcategory')
        amount = request.POST.get('amount')
        comment = request.POST.get('comment')
      
        # Create a new expense entry for the logged-in user
        exp = expense.objects.create(
            user_id=user,  # Associate expense with the logged-in user
            date=date,
            category=category,
            subcategory=subcategory,
            amount=amount,
            comment=comment,
        )  
        exp.save()

       
        return redirect("modules:expenses")  # Redirect to expense page
       
    return render(request, 'addexpense.html')

def addfilter(request):
    user_id = request.session.get("user_id")  # Get the logged-in user ID
    
    if not user_id:
        return redirect("login:login")  # Redirect if user is not logged in
    
    #  Fetch distinct categories belonging to the logged-in user
    categories = expense.objects.filter(user_id=user_id).values_list('category', flat=True).distinct()

    context = {
        'categories': categories,
    }
    
    return render(request, 'addfilter.html', context)

def delete_expense(request, id):
    ex = expense.objects.get(id=id)
    ex.delete()
    return redirect('modules:expenses')

def investments(request):
   
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login:login")

    investments = investment.objects.filter(user_id=user_id)

    # Get filter parameters from GET request
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    category = request.GET.get('category')
    subcategory = request.GET.get('subcategory')
    min_quantity = request.GET.get('min_quantity')
    max_quantity = request.GET.get('max_quantity')
    min_amount = request.GET.get('min_amount')
    max_amount = request.GET.get('max_amount')
  
    if start_date:
        investments = investments.filter(start_date__gte=start_date)
    if end_date:
        investments = investments.filter(maturity_date__lte=end_date)
    if category:
        investments = investments.filter(category=category)
    if subcategory:
        investments = investments.filter(subcategory=subcategory)
    if min_quantity:
        investments = investments.filter(quantity__gte=min_quantity)
    if max_quantity:
        investments = investments.filter(quantity__lte=max_quantity)
    if min_amount:
        investments = investments.filter(amount__gte=min_amount)
    if max_amount:
        investments = investments.filter(amount__lte=max_amount)
    total_amount = investments.aggregate(Sum('amount'))['amount__sum'] or 0.00
    context = {
      'investments':investments,
       'total_amount' : total_amount,
    }
    return render(request, 'investment.html', context)

def addivst(request):
    if request.method == "POST":
        user_id = request.session.get("user_id")  # Retrieve the logged-in user ID from session

        if not user_id:
            return redirect("login:login")  # Redirect to login if user is not authenticated

        try:
            user = User.objects.get(user_id=user_id)  # Fetch the user using user_id
        except sign.DoesNotExist:
            return HttpResponse("User not found. Please log in again.")  # Handle missing user

       
        start_date = request.POST.get('start_date')
        maturity_date = request.POST.get('maturity_date')
        category = request.POST.get('category')
        subcategory = request.POST.get('subcategory')
        quantity = request.POST.get('quantity')
        price_per_unit = request.POST.get('price_per_unit')
        amount = request.POST.get('amount')
        comment = request.POST.get('comment')
        if price_per_unit is None or price_per_unit.strip() == "":
          return HttpResponse("Error: price_per_unit is missing!", status=400)
        # Create a new investment entry for the logged-in user
        ivst = investment.objects.create(
            user_id=user,  # Associate investment with the logged-in user
            start_date=start_date,
            maturity_date=maturity_date,
            category=category,
            subcategory=subcategory,
            quantity=quantity,
            price_per_unit=price_per_unit,
            amount=amount,
            comment=comment,
        )   
        ivst.save()
        return redirect('modules:investment')
    return render(request, 'addivst.html')

def addfilterivst(request):
    user_id = request.session.get("user_id")  # Get the logged-in user ID
    
    if not user_id:
        return redirect("login:login")  # Redirect if user is not logged in
    
    # ✅ Fetch distinct categories belonging to the logged-in user
    categories = investment.objects.filter(user_id=user_id).values_list('category', flat=True).distinct()

    context = {
        'categories': categories,
    }
    return render(request, 'addfilterivst.html', context)


def delete_investment(request, ivst_id):
    inv = investment.objects.get(ivst_id=ivst_id)
    inv.delete()
    return redirect('modules:investment')

def tax(request):
  return render(request, 'tax.html')

def goal(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login:login")

    goals = fgoal.objects.filter(user_id=user_id)

    # Get filter parameters from GET request
    set_date = request.GET.get('set_date')
    target_date = request.GET.get('target_date')
    priority = request.GET.get('priority')
    min_amount = request.GET.get('min_amount')
    max_amount = request.GET.get('max_amount')
    min_savings = request.GET.get('min_savings')
    max_savings = request.GET.get('max_savings')
    min_balance = request.GET.get('min_balance')
    max_balance = request.GET.get('max_balance')

    if set_date:
        goals = goals.filter(set_date__gte=set_date)
    if target_date:
        goals = goals.filter(target_date__lte=target_date)
    if priority:
        goals = goals.filter(priority=priority)
    if min_amount:
        goals = goals.filter(total_amount_needed__gte=min_amount)
    if max_amount:
        goals = goals.filter(total_amount_needed__lte=max_amount)
    if min_savings:
        goals = goals.filter(current_savings__gte=min_savings)
    if max_savings:
        goals = goals.filter(current_savings__lte=max_savings)
    if min_balance:
        goals = goals.filter(remaining_balance__gte=min_balance)
    if max_balance:
        goals = goals.filter(remaining_balance__lte=max_balance)
    total_amount = goals.aggregate(Sum('remaining_balance'))['remaining_balance__sum'] or 0.00
    
    context = {
      'goals':goals,
      'total_amount' : total_amount,
    }
    return render(request, 'goals.html', context)

def addgoals(request):
    if request.method == "POST":
        user_id = request.session.get("user_id")  # Retrieve logged-in user ID from session

        if not user_id:
            return redirect("login:login")  # Redirect to login if user is not authenticated

        try:
            user = User.objects.get(user_id=user_id)  # Fetch the user using user_id
        except sign.DoesNotExist:
            return HttpResponse("User not found. Please log in again.")  # Handle missing user

        set_date = request.POST.get('set_date')
        goal_name = request.POST.get('goal_name')
        total_amount_needed = request.POST.get('total_amount_needed') 
       
        current_savings = request.POST.get('current_savings')
        remaining_balance = float(total_amount_needed) - float(current_savings)  # Calculate remaining balance
        target_date = request.POST.get('target_date')
        priority = request.POST.get('priority')
        comment = request.POST.get('comment')
       
        # Create a new goal entry for the logged-in user
        goal = fgoal.objects.create(
            user_id=user,  # Associate goal with the logged-in user
            set_date=set_date,
            goal_name=goal_name,
            total_amount_needed=total_amount_needed,
            current_savings=current_savings,
            remaining_balance=remaining_balance,
            target_date=target_date,
            priority=priority,
            comment=comment,
        )
        goal.save()
        return redirect('modules:goals')
    return render(request, 'addgoals.html')
  
def addfiltergoals(request):

    priorities = ['High', 'Medium', 'Low']
    context = {
        'priorities': priorities,
    }
    return render(request, 'addfiltergoals.html', context)


def delete_goal(request, goal_id):
    goa = fgoal.objects.get(goal_id=goal_id)
    goa.delete()
    return redirect('modules:goals')

def budge(request):
      
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login:login")

    bud = budget.objects.filter(user_id=user_id)

    # Get filter parameters from GET request
    set_date = request.GET.get('set_date')
    category = request.GET.get('category')
    frequency = request.GET.get('frequency')
    min_limit = request.GET.get('min_limit')
    max_limit = request.GET.get('max_limit')

    if set_date:
        budgets = budgets.filter(set_date__gte=set_date)
    if category:
        budgets = budgets.filter(category=category)
    if frequency:
        budgets = budgets.filter(frequency=frequency)
    if min_limit:
        budgets = budgets.filter(limit__gte=min_limit)
    if max_limit:
        budgets = budgets.filter(limit__lte=max_limit)
  
    context = {   
         'bud': bud,
    }
    return render(request, 'budget.html', context)

def addbudget(request):
    if request.method == "POST":
        user_id = request.session.get("user_id")  # Retrieve logged-in user ID from session

        if not user_id:
            return redirect("login:login")  # Redirect to login if user is not authenticated

        try:
            user = User.objects.get(user_id=user_id)  # Fetch the user using user_id
        except User.DoesNotExist:
            return HttpResponse("User not found. Please log in again.")  # Handle missing user

        set_date = request.POST.get('set_date')
        category = request.POST.get('category')
        limit = request.POST.get('limit')
        frequency = request.POST.get('frequency')
        comment = request.POST.get('comment')
        # Create a new budget entry for the logged-in user
        buget = budget.objects.create(
            user_id=user,  # Associate budget with the logged-in user
            set_date=set_date,
            category=category,
            limit=limit,
            frequency=frequency,
            comment=comment,
        )  
        buget.save()
        return redirect('modules:budget')
     #  Fetch only the categories from the expense table for the logged-in user
    user_id = request.session.get("user_id")
    categories = expense.objects.filter(user_id=user_id).values_list('category', flat=True).distinct()
    
    context = {
        'categories': categories,
    }
    return render(request, 'addbudget.html', context)
  
def addfilterbudget(request):
   # Get distinct values for filters
  frequencies = ['Monthly', 'Yearly']
  user_id = request.session.get("user_id")  # Get the logged-in user ID
    
  if not user_id:
        return redirect("login:login")  # Redirect if user is not logged in
    
    # ✅ Fetch distinct categories belonging to the logged-in user
  categories = budget.objects.filter(user_id=user_id).values_list('category', flat=True).distinct()

  context = {
        
        'frequencies': frequencies,
        'categories': categories,
    }
  return render(request, 'addfilterbudget.html', context)


def delete_bud(request, budget_id):
    bu = budget.objects.get(budget_id=budget_id)
    bu.delete()
    return redirect('modules:budget')

def insurance(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login:login")

    insurances = insu.objects.filter(user_id=user_id)

    # Get filter parameters from GET request
    policy_type = request.GET.get('policy_type')
    provider = request.GET.get('provider')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    min_premium = request.GET.get('min_premium')
    max_premium = request.GET.get('max_premium')
    payment_frequency = request.GET.get('payment_frequency')

    if policy_type:
        insurances = insurances.filter(policy_type=policy_type)
    if provider:
        insurances = insurances.filter(provider=provider)
    if start_date:
        insurances = insurances.filter(start_date__gte=start_date)
    if end_date:
        insurances = insurances.filter(end_date__lte=end_date)
    if min_premium:
        insurances = insurances.filter(premium_amount__gte=min_premium)
    if max_premium:
        insurances = insurances.filter(premium_amount__lte=max_premium)
    if payment_frequency:
        insurances = insurances.filter(payment_frequency=payment_frequency)
   
    context = {
      'insurances': insurances,
     
    }
    return render(request, 'insurance.html', context)


def addinsurance(request):
    if request.method == "POST":
        user_id = request.session.get("user_id")  # Retrieve the logged-in user ID from session
        
        if not user_id:
            return redirect("login:login")  # Redirect to login if user is not authenticated

        try:
            user = User.objects.get(user_id=user_id)  # Fetch the user object using user_id
        except User.DoesNotExist:
            return HttpResponse("User not found. Please log in again.")  # Handle missing user

        policy_name = request.POST.get('policy_name')
        policy_type = request.POST.get('policy_type')
        provider = request.POST.get('provider')
        policy_no = request.POST.get('policy_no')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        premium_amount = request.POST.get('premium_amount')
        payment_frequency = request.POST.get('payment_frequency')
        coverage_amount = request.POST.get('coverage_amount')
        comment = request.POST.get('comment')
        
        # ✅ Create a new insurance entry for the logged-in user
        ins = insu.objects.create(
            user_id=user,  
            policy_name=policy_name,
            policy_type=policy_type,
            provider=provider,
            policy_no=policy_no,
            start_date=start_date,
            end_date=end_date,
            premium_amount=premium_amount,
            payment_frequency=payment_frequency,
            coverage_amount=coverage_amount,
            comment=comment,
        )
        ins.save()
        return redirect('modules:insurance')
    return render(request, 'addinsurance.html')

def addfilterinsurance(request):
 # Get distinct values for filters
  user_id = request.session.get("user_id")  # Get the logged-in user ID
    
  if not user_id:
        return redirect("login:login")  # Redirect if user is not logged in
    
    # ✅ Fetch distinct categories belonging to the logged-in user
  policy_types = insu.objects.filter(user_id=user_id).values_list('policy_type', flat=True).distinct()
  providers = insu.objects.filter(user_id=user_id).values_list('provider', flat=True).distinct()
  payment_frequencies = ['Monthly', 'Quarterly', 'Half Yearly', 'Yearly']
  
  context = {
       
        'policy_types': policy_types,
        'providers': providers,
        'payment_frequencies': payment_frequencies,
    }
  return render(request, 'addfilterinsurance.html',context)


def delete_insurance(request, insu_id):
    ins = insu.objects.get(insu_id=insu_id)
    ins.delete()
    return redirect('modules:insurance')

def summary(request):
  return render(request, 'summary.html')

