from rest_framework import serializers
from .models import Recommendation


class RecommendationSerializer(serializers.ModelSerializer):

    class Meta:
        model  = Recommendation
        fields = [
            'id', 'message', 'date',
            'type', 'source',
        ]
        read_only_fields = ['id', 'date']