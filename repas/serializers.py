from rest_framework import serializers
from .models import Repas, RepasComponent

class RepasComponentSerializer(serializers.ModelSerializer):

    class Meta:
        model  = RepasComponent
        fields = [
            'id', 'nom', 'quantite',
            'calories', 'proteines', 'glucides', 'lipides',
        ]


class RepasSerializer(serializers.ModelSerializer):
    composants = RepasComponentSerializer(many=True, read_only=True)

    class Meta:
        model  = Repas
        fields = [
            'id', 'nom', 'date',
            'image', 'total_calories',
            'notes', 'composants',
        ]
        read_only_fields = ['id', 'date', 'total_calories']