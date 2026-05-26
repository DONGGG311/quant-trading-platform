from django.contrib import admin
from .models import Stock, KLine

admin.site.register(Stock)
admin.site.register(KLine)
