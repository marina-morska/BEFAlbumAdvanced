from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404

from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView, DeleteView, TemplateView, ListView

from albums.models import Album, Memory, CollectedExperience
from albums.forms import CreateAlbumForm, MemoryForm, EditAlbumForm
from albums.mixins import UserAlbumRequiredMixin, AlbumOwnerMixin, MemoryOwnerMixin
from experiences.models import Experience


class HomeTemplateView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        album = None
        if self.request.user.is_authenticated:
            album = Album.objects.filter(user=self.request.user).first()
        context['album'] = album
        return context


# def home(request):
#     album_id = request.session.get('album_id')
#     album = None
#
#     if album_id:
#         album = Album.objects.filter(pk=album_id).first()
#
#     all_albums = Album.objects.all()
#
#     return render(request, 'home.html', {
#         'album': album,
#         'all_albums': all_albums
#     })

class CreateAlbumView(LoginRequiredMixin, CreateView):
    model = Album
    form_class = CreateAlbumForm
    success_url = reverse_lazy('experiences:experiences')
    template_name = 'albums/create_album.html'
    login_url = reverse_lazy('welcome')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            existing_album = Album.objects.filter(user=self.request.user).first()
            if existing_album is not None:
                return redirect('album_details', pk=existing_album.id)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        self.request.session['album_id'] = self.object.pk
        return response


class AlbumDetailView(AlbumOwnerMixin,DetailView):
    model = Album
    template_name = 'albums/album_details.html'
    context_object_name = 'album'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        category_groups = []

        for category_value, category_label in Experience.CategoryChoices.choices:
            all_experiences = Experience.objects.filter(category=category_value)
            if category_value == Experience.CategoryChoices.PERSONAL:
                all_experiences = all_experiences.filter(created_by=self.object)

            collected_experiences = self.object.experiences.filter(
                category=category_value
            ).order_by('title')
            total = all_experiences.count()
            collected_count = collected_experiences.count()
            category_groups.append({
                'label': category_label,
                'experiences': collected_experiences,
                'total': total,
                'collected_count': collected_count,
            })

        context['category_groups'] = category_groups
        earned_badges = list(
            self.object.earned_badges.select_related('badge').all()
        )
        category_badge_names = {
            'Burgas Treasures',
            'Eurovision Fever',
            'Beyond Burgas',
            'Taste Bulgaria',
            'Eurovision Explorer',
        }
        context['earned_badges'] = earned_badges
        context['category_badges'] = [
            item for item in earned_badges if item.badge.name in category_badge_names
        ]
        context['star_badges'] = [
            item for item in earned_badges if item.badge.stars_required > 0
        ]
        context['ultimate_badge'] = next(
            (item for item in earned_badges if item.badge.name == 'Ultimate Explorer'),
            None,
        )

        collected_total = self.object.experiences.count()
        required_total = (
            Experience.PREDEFINED_EXPERIENCES_PER_CATEGORY * 4
            + Experience.MAX_PERSONAL_EXPERIENCES
        )
        context['collected_total'] = collected_total
        context['required_total'] = required_total
        context['overall_progress'] = min(collected_total, required_total)

        star_thresholds = (15, 30, 50)
        next_star_threshold = next(
            (threshold for threshold in star_thresholds
             if self.object.collected_stars < threshold),
            50,
        )
        context['star_progress_max'] = next_star_threshold
        context['star_progress_value'] = min(
            self.object.collected_stars, next_star_threshold
        )
        context['star_progress_complete'] = self.object.collected_stars >= 50

        return context


class AlbumEditView(UserAlbumRequiredMixin, UpdateView):
    model = Album
    form_class = EditAlbumForm
    template_name = 'albums/album_edit.html'
    context_object_name = 'album'

    def get_object(self, queryset=None):
        return self.album

    def get_success_url(self):
        return reverse_lazy('album_details', kwargs={'pk': self.album.pk})


class AlbumDeleteView(UserAlbumRequiredMixin, DeleteView):
    model = Album
    template_name = 'albums/album_delete.html'

    def get_object(self, queryset=None):
        return self.album

    def get_success_url(self):
        self.request.session.pop('album_id', None)
        return reverse_lazy('home')


class CreateMemoryView(UserAlbumRequiredMixin, CreateView):
    model = Memory
    form_class = MemoryForm
    success_url = reverse_lazy('experiences:experiences')
    template_name = 'memories/create_memory.html'

    def _get_memory_create_redirect(self):
        self.experience = get_object_or_404(Experience, pk=self.kwargs['experience_pk'])

        has_collected_experiences = CollectedExperience.objects.filter(
            album=self.album,
            experience=self.experience
        ).exists()
        if not has_collected_experiences:
            return redirect('experiences:experiences')

        existing_memory = Memory.objects.filter(
            album=self.album,
            experience=self.experience
        ).first()
        if existing_memory:
            return redirect('memory_edit', pk=existing_memory.pk)

        return None

    def get(self, request, *args, **kwargs):
        redirect_response = self._get_memory_create_redirect()
        if redirect_response:
            return redirect_response
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        redirect_response = self._get_memory_create_redirect()
        if redirect_response:
            return redirect_response
        return super().post(request, *args, **kwargs)


    # def dispatch(self, request, *args, **kwargs):
    #     album_id = request.session.get('album_id')
    #
    #     if not album_id:
    #         return redirect('create_album')
    #
    #     self.experience = get_object_or_404(Experience, pk=kwargs['experience_pk'])
    #     self.album = get_object_or_404(Album, pk=album_id)
    #
    #     collected = CollectedExperience.objects.filter(
    #         album=self.album,
    #         experience=self.experience
    #     ).exists()
    #
    #     if not collected:
    #         return redirect('experiences:experiences')
    #
    #     existing_memory = Memory.objects.filter(
    #         album=self.album,
    #         experience=self.experience
    #     ).first()
    #
    #     if existing_memory:
    #         return redirect('memory_edit', pk=existing_memory.pk)
    #
    #     return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        initial = super().get_initial()
        initial['experience_title'] = self.experience.title
        return initial

    def form_valid(self, form):
        form.instance.album = self.album
        form.instance.experience = self.experience
        return super().form_valid(form)


class MemoryListView(UserAlbumRequiredMixin, ListView):
    model = Memory
    template_name = 'memories/memory_list.html'
    context_object_name = 'memories'

    def get_queryset(self):
        return (
            Memory.objects.
            filter(album=self.album)
            .select_related('experience')
            .order_by('-created_at')
        )


class MemoryDetailsView(MemoryOwnerMixin, DetailView):
    model = Memory
    template_name = 'memories/memory_details.html'
    context_object_name = 'memory'

class MemoryEditView(MemoryOwnerMixin, UpdateView):
    model = Memory
    form_class = MemoryForm
    template_name = 'memories/memory_edit.html'
    context_object_name = 'memory'

    def get_success_url(self):
        return reverse_lazy('memory_details', kwargs={'pk': self.object.pk})


class MemoryDeleteView(MemoryOwnerMixin, DeleteView):
    model = Memory
    template_name = 'memories/memory_delete.html'
    context_object_name = 'memory'

    def get_success_url(self):
        return reverse_lazy('album_details', kwargs={'pk': self.object.album.pk})
