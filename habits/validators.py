from rest_framework import serializers


class RewardOrLinkedHabitValidator:
    """Исключает одновременный выбор связанной привычки и вознаграждения."""

    def __call__(self, value):
        reward = value.get("reward")
        linked_habit = value.get("linked_habit")
        if reward and linked_habit:
            raise serializers.ValidationError(
                "Нельзя одновременно указывать вознаграждение и связанную привычку."
            )


class PleasantHabitValidator:
    """У приятной привычки не может быть вознаграждения или связанной привычки."""

    def __call__(self, value):
        is_pleasant = value.get("is_pleasant")
        reward = value.get("reward")
        linked_habit = value.get("linked_habit")
        if is_pleasant and (reward or linked_habit):
            raise serializers.ValidationError(
                "У приятной привычки не может быть вознаграждения "
                "или связанной привычки."
            )


class LinkedHabitIsPleasantValidator:
    """В связанные привычки могут попадать только привычки с признаком приятной."""

    def __call__(self, value):
        linked_habit = value.get("linked_habit")
        if linked_habit and not linked_habit.is_pleasant:
            raise serializers.ValidationError(
                "В связанные привычки можно выбирать только приятные привычки."
            )


class TimeToCompleteValidator:
    """Время выполнения должно быть не больше 120 секунд."""

    def __call__(self, value):
        time_to_complete = value.get("time_to_complete")
        if time_to_complete and time_to_complete > 120:
            raise serializers.ValidationError(
                "Время выполнения не может быть больше 120 секунд."
            )


class PeriodicityValidator:
    """Нельзя выполнять привычку реже, чем 1 раз в 7 дней."""

    def __call__(self, value):
        periodicity = value.get("periodicity")
        if periodicity and periodicity > 7:
            raise serializers.ValidationError(
                "Периодичность не может быть больше 7 дней."
            )
