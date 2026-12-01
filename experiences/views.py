from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView

from albums.mixins import UserAlbumRequiredMixin
from albums.models import Album, CollectedExperience
from experiences.forms import PersonalExperienceForm
from experiences.models import Experience

from badges.services import award_badges


def experiences(request):
    # album_id = request.session.get('album_id')
    album = None
    if request.user.is_authenticated:
        album = Album.objects.filter(user=request.user).first()

    experiences = Experience.objects.exclude(
        category=Experience.CategoryChoices.PERSONAL
    )

    if album:
        personal_experiences = Experience.objects.filter(
            category=Experience.CategoryChoices.PERSONAL,
            created_by=album
        )

        experiences = (experiences | personal_experiences)

        collected_ids = CollectedExperience.objects.filter(
            album_id=album
        ).values_list('experience_id', flat=True)
    else:
        collected_ids = []

    memories = {}
    if album:
        for memory in album.memories.all():
            memories[memory.experience_id] = memory

    category_order = [
        'Sights',
        'Eurovision',
        'Nearby',
        'Culinary',
        'Personal',
    ]

    experiences = sorted(
        experiences,
        key=lambda exp: (category_order.index(exp.category), exp.title)
    )

    return render(request, 'experiences.html',{
        'experiences': experiences,
        'collected_ids': collected_ids,
        'album': album,
        'memories': memories
    },)


class CreatePersonalExperienceView(UserAlbumRequiredMixin, CreateView):
    model = Experience
    form_class = PersonalExperienceForm
    template_name = 'experiences/create_personal_experience.html'
    success_url = reverse_lazy('experiences:experiences')

    def form_valid(self, form):
        # album_id = self.request.session.get('album_id')
        #
        # if not album_id:
        #     return redirect('create_album')
        #
        # album = Album.objects.filter(pk=album_id).first()
        #
        # if not album:
        #     return redirect('create_album')

        personal_experiences_count = Experience.objects.filter(
            created_by=self.album,
            category=Experience.CategoryChoices.PERSONAL,
        ).count()

        if personal_experiences_count >= Experience.MAX_PERSONAL_EXPERIENCES:
            form.add_error(
                None,
                f"You can create a maximum of {Experience.MAX_PERSONAL_EXPERIENCES} personal experiences."
            )
            return self.form_invalid(form)

        form.instance.category = Experience.CategoryChoices.PERSONAL
        form.instance.created_by = self.album

        response = super().form_valid(form)

        CollectedExperience.objects.create(
            album=self.album,
            experience=self.object,
        )

        award_badges(self.album)

        return response

class CollectExperienceView(UserAlbumRequiredMixin, View):
    def post(self, request, pk):
        experience = get_object_or_404(Experience, pk=pk)

        # if not album_id:
        #     return redirect('create_album')
        #
        # album = get_object_or_404(Album, pk=album_id)
        # experience = get_object_or_404(Experience, pk=pk)

        if experience.is_personal:
            return redirect('experiences:experiences')

        CollectedExperience.objects.get_or_create(
            album=self.album,
            experience=experience,
        )

        award_badges(self.album)

        return redirect(f"{reverse('experiences:experiences')}#experience-{experience.pk}")
