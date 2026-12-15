from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView

from accounts.forms import RegisterForm
from albums.models import Album


class AccountRegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('create_album')

    def form_valid(self, form):
        response = super().form_valid(form)

        fan_group = Group.objects.get(name='Fan')
        self.object.groups.add(fan_group)

        login(self.request, self.object)
        return response


class AccountLoginView(LoginView):
    template_name = 'accounts/login.html'

    def get_success_url(self):
        album = Album.objects.filter(user=self.request.user).first()

        if album is None:
            self.request.session.pop('album_id', None)
            return reverse('create_album')

        self.request.session['album_id'] = album.pk
        return reverse('experiences:experiences')





