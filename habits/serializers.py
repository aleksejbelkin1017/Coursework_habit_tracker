from rest_framework import serializers
from .models import Habit
from .validators import (
    RewardOrLinkedHabitValidator,
    PleasantHabitValidator,
    LinkedHabitIsPleasantValidator,
    TimeToCompleteValidator,
    PeriodicityValidator
)


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = '__all__'
        read_only_fields = ('user', 'created_at')
        validators = [
            RewardOrLinkedHabitValidator(),
            PleasantHabitValidator(),
            LinkedHabitIsPleasantValidator(),
            TimeToCompleteValidator(),
            PeriodicityValidator(),
        ]
