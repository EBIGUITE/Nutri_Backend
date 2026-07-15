from rest_framework import serializers
from .models import JourneeHistory


class JourneeHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model  = JourneeHistory
        fields = ['id', 'journee', 'consulte_le']
        read_only_fields = ['id', 'consulte_le']