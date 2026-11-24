from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic.base import TemplateView

from accounts.views import AccountRegisterView, AccountLoginView

urlpatterns = [
    path('welcome/',
         TemplateView.as_view(template_name='accounts/welcome.html'),
         name='welcome',
         ),
    path('register/', AccountRegisterView.as_view(), name='register'),
    path('login/', AccountLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
]