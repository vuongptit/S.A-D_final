from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Address, User, UserProfile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
	ordering = ["email"]
	list_display = ["email", "full_name", "role", "is_active", "is_staff"]
	search_fields = ["email", "full_name", "phone"]
	fieldsets = (
		(None, {"fields": ("email", "password")}),
		("Personal info", {"fields": ("full_name", "phone", "avatar_url")}),
		("Permissions", {"fields": ("role", "is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
		("Important dates", {"fields": ("last_login",)}),
	)
	add_fieldsets = (
		(
			None,
			{
				"classes": ("wide",),
				"fields": ("email", "full_name", "password1", "password2", "role"),
			},
		),
	)
	list_filter = ["role", "is_staff", "is_active"]


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
	list_display = ["user", "gender", "date_of_birth"]
	search_fields = ["user__email", "user__full_name"]


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
	list_display = ["user", "receiver_name", "phone", "province", "is_default"]
	list_filter = ["is_default", "province"]
	search_fields = ["user__email", "receiver_name", "phone"]
