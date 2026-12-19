from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BindTelegramChatView, HabitViewSet, PublicHabitListAPIView

router = DefaultRouter()
router.register(r"habits", HabitViewSet, basename="habit")

urlpatterns = [
    path("habits/public/", PublicHabitListAPIView.as_view(), name="public-habits"),
    path("users/telegram/", BindTelegramChatView.as_view(), name="bind-telegram"),
    path("", include(router.urls)),
]
