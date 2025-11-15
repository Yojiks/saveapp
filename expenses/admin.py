from django.contrib import admin
from .models import Category, Expense


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
	list_display = ("name", "user", "color", "created_at")
	search_fields = ("name",)
	list_filter = ("user",)


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
	list_display = ("user", "amount", "currency", "category", "date")
	search_fields = ("description",)
	list_filter = ("category", "date")
	raw_id_fields = ("user", "category")
