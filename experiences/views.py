from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import TemplateView, CreateView, UpdateView, DeleteView

from albums.mixins import UserAlbumRequiredMixin
from albums.models import Album, CollectedExperience
from experiences.forms import PersonalExperienceForm, ExperienceFilterForm, ExperienceSearchForm
from experiences.mixins import PersonalExperienceOwnerMixin
from experiences.models import Experience

from badges.tasks import award_badges_for_album


class ExperiencesView(TemplateView):
    template_name = 'experiences.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        request = self.request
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

            experiences = experiences | personal_experiences

            collected_ids = CollectedExperience.objects.filter(
                album=album
            ).values_list('experience_id', flat=True)
        else:
            collected_ids = []

        memories = {}

        if album:
            for memory in album.memories.all():
                memories[memory.experience_id] = memory

        filter_form = ExperienceFilterForm(request.GET or None)

        if filter_form.is_valid():
            selected_category = filter_form.cleaned_data['category']
            if selected_category:
                experiences = experiences.filter(category=selected_category)

        search_form = ExperienceSearchForm(request.GET or None)

        no_search_results = False
        query = ''

        if search_form.is_valid():
            query = search_form.cleaned_data['query'].strip()

            if query:
                matching_experiences = experiences.filter(
                    Q(title__icontains=query) |
                    Q(description__icontains=query)
                )

                if matching_experiences.exists():
                    experiences = matching_experiences
                else:
                    no_search_results = True

        category_order = [
            'Sights',
            'Eurovision',
            'Nearby',
            'Culinary',
            'Personal',
        ]

        experiences = sorted(
            experiences,
            key=lambda exp: (
                category_order.index(exp.category),
                exp.title
            )
        )

        context.update({
            'experiences': experiences,
            'collected_ids': collected_ids,
            'album': album,
            'memories': memories,
            'filter_form': filter_form,
            'search_form': search_form,
            'no_search_results': no_search_results,
            'query': query,
        })

        return context


class CreatePersonalExperienceView(UserAlbumRequiredMixin, CreateView):
    model = Experience
    form_class = PersonalExperienceForm
    template_name = 'experiences/create_personal_experience.html'
    success_url = reverse_lazy('experiences:experiences')

    def form_valid(self, form):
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

        # award_badges(self.album)
        award_badges_for_album.delay_on_commit(self.album.pk)

        return response


class CollectExperienceView(UserAlbumRequiredMixin, View):
    def post(self, request, pk):
        experience = get_object_or_404(Experience, pk=pk)

        if experience.is_personal:
            return redirect('experiences:experiences')

        collection, created = CollectedExperience.objects.get_or_create(
            album=self.album,
            experience=experience,
        )

        if created:
            award_badges_for_album.delay_on_commit(self.album.pk)

        # CollectedExperience.objects.get_or_create(
        #     album=self.album,
        #     experience=experience,
        # )

        # award_badges(self.album)
        # award_badges_for_album.delay_on_commit(self.album.pk)

        return redirect(f"{reverse('experiences:experiences')}#experience-{experience.pk}")


class UpdatePersonalExperienceView(PersonalExperienceOwnerMixin, UpdateView):
    model = Experience
    form_class = PersonalExperienceForm
    template_name = 'experiences/edit_personal_experiences.html'
    context_object_name = 'experience'
    success_url = reverse_lazy('experiences:experiences')


class DeletePersonalExperienceView(PersonalExperienceOwnerMixin, DeleteView):
    model = Experience
    template_name = 'delete_personal_experience.html'
    context_object_name = 'experience'
    success_url = reverse_lazy('experiences:experiences')
