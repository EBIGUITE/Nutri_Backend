from rest_framework import serializers
from .models import User, Doctor


class UserRegisterSerializer(serializers.ModelSerializer):
    """Serializer pour l'inscription d'un patient"""

    class Meta:
        model  = User
        fields = [
            'email', 'password', 'nom', 'prenom',
            'age', 'taille', 'poids', 'genre',
            'pathologie', 'description', 'allergies',
        ]

    def create(self, validated_data):
        password = validated_data.get('password')
        user = User(**validated_data)
        user.password = password  # mot de passe en clair
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    """Serializer pour afficher le profil d'un patient"""

    class Meta:
        model  = User
        fields = [
            'id', 'email', 'nom', 'prenom',
            'age', 'taille', 'poids', 'genre',
            'pathologie', 'description', 'allergies',
            'profile_picture', 'created_at',
        ]
        read_only_fields = ['id', 'email', 'created_at']


class DoctorRegisterSerializer(serializers.ModelSerializer):
    """Serializer pour l'inscription d'un médecin"""

    class Meta:
        model  = Doctor
        fields = [
            'email', 'password', 'nom',
            'prenom',
        ]

    def create(self, validated_data):
        doctor = Doctor(**validated_data)
        doctor.save()
        return doctor


class DoctorSerializer(serializers.ModelSerializer):
    """Serializer pour afficher le profil d'un médecin"""

    class Meta:
        model  = Doctor
        fields = [
            'id', 'email', 'nom', 'prenom', 'created_at',
        ]
        read_only_fields = ['id', 'email', 'created_at']