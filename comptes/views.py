from django.shortcuts import render
from datetime import date
from repas.models import Journee

from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User
from .serializers import (
    UserRegisterSerializer,
    UserSerializer,
)


def get_tokens_for_user(user):
    """Génère les tokens JWT pour un utilisateur"""
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access':  str(refresh.access_token),
    }


#Inscription patient
class UserRegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            tokens = get_tokens_for_user(user)
            return Response({
                'message': 'Compte créé avec succès',
                'tokens':  tokens,
                'user':    user.serialize(),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Connexion patient 
class UserLoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email    = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {'error': 'Email et mot de passe requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email=email, password=password)
            tokens = get_tokens_for_user(user)
            return Response({
                'message': 'Connexion réussie',
                'tokens':  tokens,
                'user':    user.serialize(),
            }, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response(
                {'error': 'Email ou mot de passe incorrect'},
                status=status.HTTP_401_UNAUTHORIZED
            )


# Profil patient
class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class   = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
    
    def update(self, request, *args, **kwargs):
        ancienne_pathologie = request.user.pathologie

        # Mise à jour normale du profil
        response = super().update(request, *args, **kwargs)

        # Si la pathologie a changé, on vide la journée du jour
        nouvelle_pathologie = request.user.pathologie
        if ancienne_pathologie != nouvelle_pathologie:
            journee_aujourd_hui = Journee.objects.filter(
                user=request.user,
                date=date.today()
            ).first()

            if journee_aujourd_hui:
                for moment in journee_aujourd_hui.moments.all():
                    moment.recettes_analysees.all().delete()

                journee_aujourd_hui.verdict_global = ''
                journee_aujourd_hui.analyse_global = ''
                journee_aujourd_hui.suggestions = []
                journee_aujourd_hui.save()

        return response