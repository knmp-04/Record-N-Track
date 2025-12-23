from django.contrib import admin
from django.urls import path
from modules import views

app_name = "modules"


urlpatterns = [
    path('income/', views.inco, name='income'),
    path('delete_income/<int:income_id>/', views.delete_income, name='delete_income'),
    path("addincome/",views.addincome, name='addincome'),
    path("addfilterincome/",views.addfilterincome, name='addfilterincome'),
  
    path("expenses/",views.expenses, name='expenses'),
    path('delete_expense/<int:id>/', views.delete_expense, name='delete_expense'),
    path("addexpense/",views.addexpense, name='addexpense'),
    path("addfilter/",views.addfilter, name='addfilter'),
     
    
    path("investment/",views.investments, name='investment'),
     path('delete_investment/<int:ivst_id>/', views.delete_investment, name='delete_investment'),
    path("addivst/",views.addivst, name='addivst'),
    path("addfilterivst/",views.addfilterivst, name='addfilterivst'),
    
    path("tax/",views.tax, name='tax'),
    
    path("goals/",views.goal, name='goals'),
     path('delete_goal/<int:goal_id>/', views.delete_goal, name='delete_goal'),
    path("addgoals/",views.addgoals, name='addgoals'),
    path("addfiltergoals/",views.addfiltergoals, name='addfiltergoals'),
    
    path("budget/",views.budge, name='budget'),
    path('delete_budget/<int:budget_id>/', views.delete_bud, name='delete_budget'),
    path("addbudget/",views.addbudget, name='addbudget'),
    path("addfilterbudget/",views.addfilterbudget, name='addfilterbudget'),
    
    path("insurance/",views.insurance, name='insurance'),
     path('delete_insurance/<int:insu_id>/', views.delete_insurance, name='delete_insurance'),
    path("addinsurance/",views.addinsurance, name='addinsurance'),
    path("addfilterinsurance/",views.addfilterinsurance, name='addfilterinsurance'),
    
    path("summary/",views.summary, name='summary'),
]
