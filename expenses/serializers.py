from rest_framework import serializers

from .models import Category, Expense
from django.contrib.auth import get_user_model


User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "color", "parent", "created_at")
        read_only_fields = ("id", "created_at")

    def create(self, validated_data):
        request = self.context.get("request")
        if request and not validated_data.get("user"):
            validated_data["user"] = request.user
        return super().create(validated_data)


class ExpenseSerializer(serializers.ModelSerializer):
    category__name = serializers.CharField(source='category.name', read_only=True, allow_null=True)

    class Meta:
        model = Expense
        fields = (
            "id",
            "user",
            "category",
            "category__name",
            "amount",
            "currency",
            "date",
            "description",
            "receipt",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "user", "category__name")

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive")
        return value

    def create(self, validated_data):
        # Ensure the request user is set if available in context
        request = self.context.get("request")
        if request and not validated_data.get("user"):
            validated_data["user"] = request.user
        return super().create(validated_data)
