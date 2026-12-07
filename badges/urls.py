from django.urls import path

from badges.views import BadgeListView

app_name = 'badges'
urlpatterns = [
    path('', BadgeListView.as_view(), name='list'),
]