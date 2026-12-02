from celery import shared_task

from albums.models import Album
from badges.services import award_badges


@shared_task
def award_badges_for_album(album_id):
    album = Album.objects.filter(pk=album_id).first()
    if album is not None:
        award_badges(album)
