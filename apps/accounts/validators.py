from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

User = get_user_model()


def validate_unique_email(email: str) -> None:
    if User.objects.filter(email=email).exists():
        raise ValidationError("A user with this email already exists.")


def validate_unique_username(username: str) -> None:
    if User.objects.filter(username=username).exists():
        raise ValidationError("A user with this username already exists.")
