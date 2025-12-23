from django.contrib import admin
from modules.models import income
from modules.models import expense
from modules.models import investment
from modules.models import fgoal
from modules.models import budget
from modules.models import insu

# Register your models here.
admin.site.register(income)
admin.site.register(expense)
admin.site.register(investment)
admin.site.register(fgoal)
admin.site.register(budget)
admin.site.register(insu)