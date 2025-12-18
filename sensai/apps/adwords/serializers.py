from rest_framework import serializers
from .models import Location


class LocationSerializer(serializers.ModelSerializer):
    """
    Default location serializer, used for campaign location
    """
    class Meta:
        model = Location
        fields = ['criteria_id', 'name', 'country_code', 'target_type']