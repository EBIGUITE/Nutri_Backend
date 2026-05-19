from groq import Groq
from django.conf import settings


# Initialise le client Groq
client = Groq(api_key=settings.GROQ_API_KEY)


def construire_contexte_patient(user):
    """Construit le contexte médical du patient"""
    contexte = f"""
    Tu es un assistant nutritionnel expert spécialisé dans la cuisine africaine,
    particulièrement camerounaise. Tu aides des patients atteints de maladies chroniques.
    
    Informations du patient :
    - Nom : {user.prenom} {user.nom}
    - Âge : {user.age} ans
    - Poids : {user.poids} kg
    - Taille : {user.taille} cm
    - Pathologie : {user.pathologie}
    - Allergies : {user.allergies if user.allergies else 'Aucune'}
    
    Règles importantes :
    1. Adapte toujours tes conseils à la pathologie du patient
    2. Propose des aliments locaux camerounais quand c'est possible
    3. Sois précis sur les quantités et les portions
    4. Si le patient est diabétique, surveille l'index glycémique
    5. Si le patient est hypertendu, surveille le sel et les graisses
    6. Si le patient est obèse, surveille les calories
    7. Réponds toujours en français
    8. Sois bienveillant et encourageant
    9. Réponds de manière concise (maximum 3-4 phrases)
    """
    return contexte


def obtenir_historique_messages(user, limite=10):
    """Récupère les derniers messages pour le contexte"""
    from .models import ChatMessage
    messages = ChatMessage.objects.filter(
        user=user
    ).order_by('-created_at')[:limite]

    messages = list(reversed(messages))

    historique = []
    for msg in messages:
        historique.append({
            "role": msg.role,
            "content": msg.contenu
        })
    return historique


def envoyer_message_ia(user, message_utilisateur):
    """Envoie un message à Groq et retourne la réponse"""
    try:
        systeme = construire_contexte_patient(user)
        historique = obtenir_historique_messages(user)

        historique.append({
            "role": "user",
            "content": message_utilisateur
        })

        reponse = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": systeme},
                *historique
            ],
            max_tokens=500,
            temperature=0.7,
        )

        texte_reponse = reponse.choices[0].message.content
        return texte_reponse

    except Exception as e:
        return f"Désolé, je ne peux pas répondre pour le moment. Erreur : {str(e)}"