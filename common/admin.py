from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'nickname')
    list_filter = ('role',)
    search_fields = ('user__username', 'nickname')
