from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpRequest
from django.shortcuts import redirect

from albums.models import Album, Memory


class UserAlbumRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        self.album = Album.objects.filter(user=request.user).first()
        if self.album is None:
            return redirect('create_album')

        return super().dispatch(request, *args, **kwargs)


class AlbumOwnerMixin(LoginRequiredMixin):
    request: HttpRequest

    def get_queryset(self):
        return Album.objects.filter(user=self.request.user)


class MemoryOwnerMixin(LoginRequiredMixin):
    request: HttpRequest
    def get_queryset(self):
        return Memory.objects.filter(album__user=self.request.user)