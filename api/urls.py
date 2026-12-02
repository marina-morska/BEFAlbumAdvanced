from django.urls import path

from api.views import ExperienceListView, ExperienceDetailView

urlpatterns = [
    path('experiences/', ExperienceListView.as_view(), name='experiences-list'),
    path('experiences/<int:pk>/', ExperienceDetailView.as_view(), name='experience-detail'),
]