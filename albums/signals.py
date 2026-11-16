from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from albums.models import CollectedExperience, Album
from badges.services import award_badges

@receiver(post_save, sender=CollectedExperience)
def award_badge_if_eligible(sender, instance, created, **kwargs):
    if created:
        award_badges(instance.album)


@receiver(post_delete, sender=CollectedExperience)
def recalculate_stars_on_delete(sender, instance, **kwargs):
    try:
        album = instance.album
    except Album.DoesNotExist:
        return

    album.collected_stars = sum(
        collection.experience.stars for collection in album.collected.select_related('experience')
    )
    album.save(update_fields=['collected_stars'])