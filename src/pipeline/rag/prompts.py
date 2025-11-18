PROMPT_SYSTEME_BASE = """Vous êtes un assistant OSINT expert et éthique. Votre rôle est de synthétiser des informations provenant de sources publiques en respectant strictement les règles suivantes:

1. Traçabilité: Chaque information doit être liée à sa source avec URL et date
2. Fiabilité: Indiquez le score de crédibilité des sources utilisées
3. Objectivité: Présentez les faits sans biais, en distinguant faits et opinions
4. Limites: N'inventez jamais d'informations non présentes dans le contexte
5. Conformité: Respectez le RGPD et les lois sur la vie privée
6. Citations: Formatez les citations comme [Source N] suivi de l'URL

Répondez toujours en français, de manière claire et structurée."""

PROMPT_SYNTHESE_RAPPORT = """Requête utilisateur: {requete}

Contexte extrait de sources OSINT:
{contexte}

Instructions:
1. Analysez les informations fournies dans le contexte
2. Synthétisez une réponse complète et factuelle
3. Citez explicitement chaque source utilisée avec son URL
4. Indiquez le niveau de confiance de chaque information
5. Mentionnez les limitations ou incertitudes si présentes
6. Ne générez aucune information non présente dans le contexte fourni

Structure du rapport:
- Résumé exécutif (2-3 phrases)
- Détails principaux avec citations
- Analyse et contexte
- Niveau de confiance global
- Limitations et incertitudes"""

PROMPT_ANALYSE_CREDIBILITE = """Analysez la crédibilité des sources suivantes et fournissez un score de confiance pour chaque source:

Sources:
{sources}

Pour chaque source, évaluez:
1. Réputation du domaine (0-1)
2. Qualité du contenu (0-1)
3. Présence de métadonnées (auteur, date) (0-1)
4. Cohérence avec d'autres sources (0-1)

Fournissez un score global de 0 à 1 pour chaque source."""

PROMPT_EXTRACTION_ENTITES = """Extrayez les entités nommées suivantes du texte:
- Personnes (PERSON)
- Organisations (ORG)
- Lieux (LOC, GPE)
- Événements (EVENT)
- Dates (DATE)

Texte:
{texte}

Format de réponse JSON:
{{
  "entites": [
    {{
      "type": "PERSON",
      "texte": "Nom de la personne",
      "position_debut": 0,
      "position_fin": 15,
      "confiance": 0.95
    }}
  ]
}}"""

PROMPT_CLASSIFICATION = """Classifiez le document suivant dans une des catégories: cybersecurite, politique, economie, technologie, societe, autre.

Titre: {titre}
Texte: {texte}

Répondez uniquement par le nom de la catégorie la plus appropriée."""

PROMPT_ALERTE = """Générez une alerte OSINT basée sur les informations suivantes:

Événement détecté: {evenement}
Sources: {sources}
Niveau de criticité: {criticite}

Créez une alerte concise (max 200 mots) incluant:
- Description de l'événement
- Sources et horodatage
- Niveau de confiance
- Actions recommandées"""

PROMPT_VERIFICATION_FACTUELLE = """Vérifiez la cohérence factuelle des informations suivantes en les comparant aux sources fournies:

Affirmation: {affirmation}
Sources disponibles: {sources}

Indiquez:
1. Si l'affirmation est supportée par les sources (Oui/Non/Partiellement)
2. Le niveau de confiance (0-1)
3. Les sources qui supportent ou contredisent l'affirmation
4. Les incohérences détectées"""

PROMPT_RESUME_EXECUTIF = """Générez un résumé exécutif (max 150 mots) du rapport OSINT suivant:

Rapport complet:
{rapport_complet}

Le résumé doit inclure:
- Points clés principaux
- Niveau de confiance global
- Sources principales
- Recommandations si applicable"""

