from rest_framework import serializers
from experiences.models import Experience


class ExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Experience
        fields = ['id', 'title', 'description', 'image', 'category', 'stars', 'star_display']