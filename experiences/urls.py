from django.urls import path
from experiences import views

app_name = 'experiences'
urlpatterns = [
    path('', views.ExperiencesView.as_view(), name='experiences'),
    path('create-personal/',
         views.CreatePersonalExperienceView.as_view(),
         name='create_personal_experience'),
    path('<int:pk>/collect_experience/',
         views.CollectExperienceView.as_view(),
         name='collect_experience'),
    path('personal/<int:pk>/edit/',
         views.UpdatePersonalExperienceView.as_view(),
         name='edit_personal_experience'),
    path('personal/<int:pk>/delete/',
         views.DeletePersonalExperienceView.as_view(),
         name='delete_personal_experience'),
]