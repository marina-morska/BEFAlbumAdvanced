from albums.mixins import UserAlbumRequiredMixin
from experiences.models import Experience


class PersonalExperienceOwnerMixin(UserAlbumRequiredMixin):
    def get_queryset(self):
        return Experience.objects.filter(
            category=Experience.CategoryChoices.PERSONAL,
            created_by=self.album
        )
