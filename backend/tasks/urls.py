from rest_framework.routers import DefaultRouter
from django.urls import path
from .views import AdminStatsView, TaskViewSet

router = DefaultRouter()
router.register(r'tasks', TaskViewSet, basename='task')

urlpatterns = [
    path('dashboard/stats/', AdminStatsView.as_view(), name='admin-stats'),
]

urlpatterns += router.urls
