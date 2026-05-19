from rest_framework import serializers
from .models import SuiviNutritionnel, RepasHistory


class SuiviNutritionnelSerializer(serializers.ModelSerializer):
#Configuration de serializer
    class Meta:
        model  = SuiviNutritionnel
        fields = [
            'id', 'date', 'total_calories',
            #'objectif_calorique', 'objectif_atteint',
        ]
        read_only_fields = ['id', 'date'] #'objectif_atteint']


class RepasHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model  = RepasHistory
        fields = ['id', 'repas', 'consulte_le']
        read_only_fields = ['id', 'consulte_le']