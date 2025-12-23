from django.contrib import admin
from django.urls import path
from login import views

app_name = "login"
 
urlpatterns = [
    path("",views.getstarted, name='getstarted'),
    path('forgot_password/', views.forgot_password, name='forgot_password'),
    path('change_password/', views.change_password, name='change_password'),
    path("getstarted/",views.getstarted, name='getstarted'),
    path("login/",views.login, name='login'),
    path("signup/",views.signup, name='signup'),
    path("dashboard/",views.dashboard, name='dashboard'),
    path('summary-data/', views.get_summary_data, name='summary-data'),
  
    path("addincome/",views.addincome, name='addincome'),
    path("addfilterincome/",views.addfilterincome, name='addfilterincome'),
        
    path("expenses/",views.expenses, name='expenses'),
    path("addexpense/",views.addexpense, name='addexpense'),
    path("addfilter/",views.addfilter, name='addfilter'),
       
   
    path("addivst/",views.addivst, name='addivst'),
    path("addfilterivst/",views.addfilterivst, name='addfilterivst'),
    
    path("tax/",views.tax, name='tax'),
   
    path("budget/",views.budget, name='budget'),
  
    path("logout/",views.logout, name='logout'),
    
    path("calculator/",views.calculator, name='calculator'),
    path("sip_calculator/",views.sip_calculator, name='sip_calculator'),
    path("emi_calculator/",views.emi_calculator, name='emi_calculator'),
    path("calendar/",views.calendar, name='calendar'),
    path("settings/",views.settings, name='settings'),
    path("notifications/",views.notifications, name='notifications'),
     path("mark-read/<int:notification_id>/", views.mark_notification_read, name="mark_notification_read"),
    
    path('send_notification/', views.send_notification, name='send_notification'),  # ✅ Ensure this exists
    path("profile/",views.profile, name='profile'),
   
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('manage_users/', views.manage_users, name='manage_users'),
    path('admin_data/', views.admin_data, name='admin_data'),
    
    path('add_user/', views.add_user, name='add_user'),
    path('update_user/<int:user_id>/', views.update_user, name='update_user'),
    path('delete_user/<int:user_id>/', views.delete_user, name='delete_user'),
    
    path('admin_income/', views.admin_income, name='admin_income'),
    path('admin_expense/', views.admin_expense, name='admin_expense'),
    path('admin_investment/', views.admin_investment, name='admin_investment'),
    path('admin_goal/', views.admin_goal, name='admin_goal'),
    path('admin_budget/', views.admin_budget, name='admin_budget'),
    path('admin_insurance/', views.admin_insurance, name='admin_insurance'),
]
