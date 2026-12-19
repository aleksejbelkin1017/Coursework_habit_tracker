from rest_framework import serializers

from .models import Habit
from .validators import (
    LinkedHabitIsPleasantValidator,
    PeriodicityValidator,
    PleasantHabitValidator,
    RewardOrLinkedHabitValidator,
    TimeToCompleteValidator,
)


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = ("user", "created_at")
        validators = [
            RewardOrLinkedHabitValidator(),
            PleasantHabitValidator(),
            LinkedHabitIsPleasantValidator(),
            TimeToCompleteValidator(),
            PeriodicityValidator(),
        ]


class BindTelegramSerializer(serializers.Serializer):
    """Сериализатор для привязки chat_id Telegram."""

    chat_id = serializers.CharField(max_length=50, required=True)
