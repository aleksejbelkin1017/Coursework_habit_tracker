from rest_framework import viewsets, generics
from rest_framework.permissions import IsAuthenticated
from .models import Habit
from .serializers import HabitSerializer
from .permissions import IsOwner
from .pagination import HabitPagination


class HabitViewSet(viewsets.ModelViewSet):
    """
    CRUD для привычек пользователя.
    """
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    pagination_class = HabitPagination

    def get_queryset(self):
        # Пользователь видит только свои привычки
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        # При создании автоматически привязываем текущего пользователя
        serializer.save(user=self.request.user)


class PublicHabitListAPIView(generics.ListAPIView):
    """
    Список публичных привычек (только чтение).
    """
    serializer_class = HabitSerializer
    queryset = Habit.objects.filter(is_public=True)
    permission_classes = [IsAuthenticated]
    pagination_class = HabitPagination
