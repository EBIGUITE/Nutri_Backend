from rest_framework import serializers
from .models import Journee, MomentRepas, MomentRepasRecette
from aliments.models import RecetteLocale

class RecetteLocaleSimpleSerializer(serializers.ModelSerializer):
    """Serializer simplifié pour RecetteLocale (utilisé dans les analyses)"""
    
    class Meta:
        model = RecetteLocale
        fields = [
            'id', 'nom', 'description',
            'portion_standard',
        ]


class MomentRepasRecetteSerializer(serializers.ModelSerializer):
    """Recette analysée dans un moment"""
    
    recette = RecetteLocaleSimpleSerializer(read_only=True)
    
    class Meta:
        model = MomentRepasRecette
        fields = [
            'id', 'recette', 'verdict', 'raisons',
            'conseils', 'alternatives', 'analyse_complete'
        ]
        read_only_fields = ['id', 'created_at']


class MomentRepasSerializer(serializers.ModelSerializer):
    """Un moment (petit déj, déjeuner, etc.) avec ses recettes"""
    
    recettes_analysees = MomentRepasRecetteSerializer(many=True, read_only=True)
    moment_display = serializers.CharField(source='get_moment_display', read_only=True)
    
    class Meta:
        model = MomentRepas
        fields = [
            'id', 'moment', 'moment_display', 'verdict',
            'analyse', 'recettes_analysees'
        ]
        read_only_fields = ['id', 'created_at']


class JourneeSerializer(serializers.ModelSerializer):
    """Journée complète avec tous ses moments"""
    
    moments = MomentRepasSerializer(many=True, read_only=True)
    
    class Meta:
        model = Journee
        fields = [
            'id', 'date', 'verdict_global', 'analyse_global',
            'suggestions', 'moments', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'verdict_global']


class JourneeDetailSerializer(serializers.ModelSerializer):
    """Journée avec détails complets et analyse"""
    
    moments = MomentRepasSerializer(many=True, read_only=True)
    user_pathologie = serializers.CharField(
        source='user.pathologie',
        read_only=True
    )
    user_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Journee
        fields = [
            'id', 'date', 'verdict_global', 'analyse_global',
            'suggestions', 'moments', 'user_info', 'user_pathologie',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_user_info(self, obj):
        return {
            'id': obj.user.id,
            'nom': obj.user.nom,
            'age': obj.user.age,
            'poids': obj.user.poids,
            'taille': obj.user.taille
        }


class MomentRepasRecetteCreateSerializer(serializers.Serializer):
    """Serializer pour ajouter une recette à un moment"""
    
    recette_id = serializers.IntegerField()
    
    def validate_recette_id(self, value):
        """Valide que la recette existe"""
        try:
            RecetteLocale.objects.get(id=value)
        except RecetteLocale.DoesNotExist:
            raise serializers.ValidationError("Recette non trouvée")
        return value


class JourneeSimulationSerializer(serializers.Serializer):
    """Serializer pour simuler une journée complète"""
    
    MOMENT_CHOICES = [
        ('petit_dejeuner', 'Petit déjeuner'),
        ('dejeuner', 'Déjeuner'),
        ('collation', 'Collation'),
        ('diner', 'Dîner'),
    ]
    
    petit_dejeuner = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        help_text="Liste d'IDs de recettes"
    )
    dejeuner = serializers.ListField(
        child=serializers.IntegerField(),
        required=False
    )
    collation = serializers.ListField(
        child=serializers.IntegerField(),
        required=False
    )
    diner = serializers.ListField(
        child=serializers.IntegerField(),
        required=False
    )
    
    def validate(self, data):
        """Valide que tous les IDs de recettes existent"""
        all_recette_ids = []
        
        for moment_key in ['petit_dejeuner', 'dejeuner', 'collation', 'diner']:
            recette_ids = data.get(moment_key, [])
            all_recette_ids.extend(recette_ids)
        
        if not all_recette_ids:
            raise serializers.ValidationError("Au moins une recette est requise")
        
        # Vérifie que tous les IDs existent
        existing = set(
            RecetteLocale.objects.filter(id__in=all_recette_ids).values_list('id', flat=True)
        )
        missing = set(all_recette_ids) - existing
        
        if missing:
            raise serializers.ValidationError(
                f"Recettes non trouvées : {missing}"
            )
        
        return data
