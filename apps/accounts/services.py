from django.contrib.auth import get_user_model

User = get_user_model()


class AccountService:

    @staticmethod
    def register_user(validated_data: dict) -> User:
        return User.objects.create_user(**validated_data)

    @staticmethod
    def update_profile(user: User, validated_data: dict) -> User:
        for attr, value in validated_data.items():
            setattr(user, attr, value)
        user.save(update_fields=list(validated_data.keys()))
        return user
