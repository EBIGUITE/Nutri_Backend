from django.shortcuts import render

from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Doctor
from .serializers import (
    UserRegisterSerializer,
    UserSerializer,
    DoctorRegisterSerializer,
    DoctorSerializer,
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


#  Inscription médecin 

class DoctorRegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = DoctorRegisterSerializer(data=request.data)
        if serializer.is_valid():
            doctor = serializer.save()
            return Response({
                'message': 'Compte médecin créé avec succès',
                'doctor':  doctor.serialize(),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


#Connexion médecin

class DoctorLoginView(APIView):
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
            doctor = Doctor.objects.get(email=email, password=password)
            return Response({
                'message': 'Connexion médecin réussie',
                'doctor':  doctor.serialize(),
            }, status=status.HTTP_200_OK)
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Email ou mot de passe incorrect'},
                status=status.HTTP_401_UNAUTHORIZED
            )


# ─── Liste patients du médecin
class DoctorPatientListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, doctor_id):
        try:
            doctor   = Doctor.objects.get(id=doctor_id)
            patients = doctor.patients.all()
            return Response({
                'patients': [p.serialize() for p in patients]
            }, status=status.HTTP_200_OK)
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Médecin non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )
