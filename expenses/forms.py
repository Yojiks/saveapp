from django import forms
from .models import Expense, Category


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ("amount", "currency", "date", "category", "description", "receipt")

    def clean_amount(self):
        v = self.cleaned_data.get("amount")
        if v is not None and v <= 0:
            raise forms.ValidationError("Amount must be positive")
        return v
