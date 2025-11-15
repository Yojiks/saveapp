from django.conf import settings
from django.db import models


class Category(models.Model):
	user = models.ForeignKey(
		settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="categories"
	)
	name = models.CharField(max_length=150)
	color = models.CharField(max_length=7, blank=True, null=True)
	parent = models.ForeignKey(
		"self", null=True, blank=True, on_delete=models.SET_NULL, related_name="children"
	)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		constraints = [
			models.UniqueConstraint(fields=["user", "name"], name="unique_category_per_user")
		]
		ordering = ["name"]

	def __str__(self) -> str:
		return f"{self.name}"


class Expense(models.Model):
	user = models.ForeignKey(
		settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="expenses"
	)
	category = models.ForeignKey(
		Category, on_delete=models.PROTECT, related_name="expenses", null=True, blank=True
	)
	amount = models.DecimalField(max_digits=12, decimal_places=2)
	currency = models.CharField(max_length=3, default="USD")
	date = models.DateField()
	description = models.TextField(blank=True)
	receipt = models.FileField(upload_to="receipts/%Y/%m/%d/", null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		indexes = [
			models.Index(fields=["user", "date"]),
			models.Index(fields=["user", "category"]),
		]
		ordering = ["-date"]

	def __str__(self) -> str:
		return f"{self.user} — {self.amount} {self.currency} @ {self.date}"
