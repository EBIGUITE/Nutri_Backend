from django.shortcuts import render
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import ChatMessage
from .services import envoyer_message_ia
from .serializers import ChatMessageSerializer


class ChatView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Récupère l'historique du chat du patient connecté"""
        messages = ChatMessage.objects.filter(user=request.user).order_by('created_at')
        return Response(
            [m.serialize() for m in messages],
            status=status.HTTP_200_OK
        )

    def post(self, request):
        """Envoie un message et obtient une réponse de l'IA"""
        contenu = request.data.get('contenu')
        if not contenu:
            return Response(
                {'error': 'Le message ne peut pas être vide'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Sauvegarde le message de l'utilisateur
        message_user = ChatMessage.objects.create(
            user=request.user,
            role='user',
            contenu=contenu
        )

        # envoie et recupération des réponses de l'IA
        
        reponse_texte = envoyer_message_ia(request.user, contenu)

        # Sauvegarde la réponse de l'IA
        message_ia = ChatMessage.objects.create(
            user=request.user,
            role='assistant',
            contenu=reponse_texte
        )

        return Response({
            'message_user': message_user.serialize(),
            'message_ia':   message_ia.serialize(),
        }, status=status.HTTP_201_CREATED)

