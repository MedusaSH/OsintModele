# OSINT IA - Système Intelligent d'Intelligence Open Source

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Side%20Project-yellow.svg)](https://github.com)

> **Note importante** : Ce projet est un **side project** personnel. Les mises à jour ne sont pas constantes et se font par périodes selon mes disponibilités. Les contributions et issues sont les bienvenues, mais les réponses peuvent prendre du temps.

## 📋 Description

OSINT IA est un système complet d'**Open Source Intelligence (OSINT)** automatisé, éthique et conforme au RGPD. Il permet la collecte, l'analyse et la synthèse d'informations provenant de sources publiques légales (sites web, flux RSS, etc.) avec génération automatique de rapports intelligents et traçables.

Le système utilise l'intelligence artificielle pour extraire des entités nommées, classifier les documents, calculer des scores de crédibilité et générer des rapports synthétiques avec citations complètes.

## ✨ Fonctionnalités Principales

### 🔍 Collecte Automatique
- **Collecte RSS** : Extraction d'articles depuis des flux RSS publics
- **Collecte Web** : Crawling de pages web avec respect de `robots.txt`
- **Respect Éthique** : Délais entre requêtes, user-agent identifié, conformité ToS

### 🧹 Traitement et Nettoyage
- Normalisation UTF-8 et suppression HTML/CSS/JS
- Détection automatique de langue
- Validation de la qualité du contenu

### 📊 Extraction d'Informations
- **NER (Named Entity Recognition)** : Extraction de personnes, organisations, lieux, événements
- **Classification Thématique** : Catégorisation automatique (cybersécurité, politique, économie, etc.)
- **Score de Crédibilité** : Évaluation automatique de la fiabilité des sources

### 🔎 Indexation et Recherche
- **Index Vectoriel FAISS** : Recherche sémantique rapide
- **Embeddings Multilingues** : Compréhension du sens des textes
- Recherche par similarité sémantique

### 🤖 Génération de Rapports RAG
- **Synthèse Intelligente** : Génération de rapports avec RAG (Retrieval-Augmented Generation)
- **Citations Automatiques** : Toutes les sources sont citées avec URLs et dates
- **Score de Confiance** : Indication du niveau de fiabilité
- **Support Multi-LLM** : Claude, OpenAI, Ollama, Hugging Face

### ✅ Conformité et Qualité
- **Checklist RGPD** : Vérification automatique de conformité
- **Traçabilité Complète** : Chaque information est liée à sa source
- **Métriques de Performance** : Suivi des performances du système

## 🏗️ Architecture

Le système suit un pipeline modulaire en 7 étapes :

```
Ingestion → Nettoyage → Extraction → Embeddings → Indexation → Synthèse RAG → Stockage
```

### Composants

- **`src/pipeline/ingestion/`** : Collecteurs RSS et Web
- **`src/pipeline/nettoyage/`** : Normalisation et validation
- **`src/pipeline/extraction/`** : NER, classification, crédibilité
- **`src/pipeline/embeddings/`** : Génération de vecteurs sémantiques
- **`src/pipeline/indexation/`** : Index FAISS pour recherche
- **`src/pipeline/rag/`** : Synthèse de rapports avec LLM
- **`src/stockage/`** : Gestionnaire MongoDB (optionnel)
- **`src/compliance/`** : Vérification de conformité
- **`src/metriques/`** : Calcul de métriques

## 🚀 Installation

### Prérequis

- Python 3.9+
- MongoDB (optionnel, pour le stockage persistant)

### Installation des Dépendances

```bash
# Cloner le repository
git clone https://github.com/votre-username/osint-ia.git
cd osint-ia

# Installer les dépendances
pip install -r requirements.txt

# Télécharger le modèle spaCy français
python -m spacy download fr_core_news_sm
```

### Configuration

1. **Copier le fichier de configuration** :
   ```bash
   cp config/config.yaml config/config.local.yaml
   ```

2. **Créer un fichier `.env`** :
   ```env
   # Backend LLM (claude, ollama, openai, huggingface_api)
   RAG_BACKEND=claude
   CLAUDE_API_KEY=votre_cle_api
   
   # MongoDB (optionnel)
   MONGODB_HOST=localhost
   MONGODB_PORT=27017
   MONGODB_DB=osint_db
   ```

3. **Modifier `config/config.yaml`** selon vos besoins

## 💻 Utilisation

### Exemple Basique

```python
from src.pipeline.pipeline_principal import PipelineOSINT

# Initialiser le pipeline
pipeline = PipelineOSINT()

# Collecter et traiter des articles RSS
documents = pipeline.collecter_et_traiter_rss(
    url_flux="https://www.lemonde.fr/rss/une.xml",
    nom_source="lemonde"
)

print(f"{len(documents)} documents collectés et traités")
```

### Génération de Rapport RAG

```python
from src.pipeline.rag.synthetiseur import SynthetiseurRAG

# Créer le synthétiseur
synthetiseur = SynthetiseurRAG(
    pipeline.indexeur, 
    pipeline.generateur_embeddings
)

# Générer un rapport
rapport = synthetiseur.generer_rapport(
    requete="Quelles sont les dernières cyberattaques majeures en France?",
    documents=documents
)

print(f"Rapport généré: {rapport.titre}")
print(f"Score de confiance: {rapport.score_confiance_global:.2f}")
```

### Script d'Exemple Complet

```bash
python scripts/exemple_utilisation.py
```

## 🔧 Configuration des Modèles LLM

Le système supporte plusieurs backends LLM :

### Claude (Anthropic) - Recommandé
```yaml
rag:
  backend: "claude"
  modele_claude: "claude-3-haiku-20240307"  # Économique
  # ou "claude-3-sonnet-20240229" pour meilleure qualité
```

### Ollama (Local, Gratuit)
```yaml
rag:
  backend: "ollama"
  modele_ollama: "llama3.2"
  ollama_url: "http://localhost:11434"
```

### OpenAI
```yaml
rag:
  backend: "openai"
  modele_openai: "gpt-4"
```

### Hugging Face
```yaml
rag:
  backend: "huggingface_api"
  modele_huggingface_api: "mistralai/Mistral-7B-Instruct-v0.2"
```

Voir `GUIDE_MODELES_LOCAUX.md` pour plus de détails.

## 📊 Schéma de Données

### DocumentOSINT

```python
{
  "doc_id": "uuid",
  "source": "lemonde.fr",
  "url": "https://...",
  "timestamp_utc": "2025-01-18T12:34:56Z",
  "titre": "Titre de l'article",
  "texte": "Contenu extrait",
  "langue": "fr",
  "entites": [
    {
      "type": "PERSON",
      "texte": "Jean Dupont",
      "confiance": 0.95
    }
  ],
  "score_credibilite": 0.85,
  "categorie": "cybersecurite",
  "tags": ["cybersecurite", "attaque"]
}
```

## 🧪 Tests

```bash
# Lancer les tests unitaires
pytest tests/test_pipeline.py -v
```

## 📁 Structure du Projet

```
.
├── config/                 # Configuration
│   └── config.yaml
├── data/                   # Données et exemples
│   └── exemples/
├── src/                    # Code source
│   ├── pipeline/          # Pipeline principal
│   ├── models/            # Schémas de données
│   ├── stockage/          # Gestionnaire MongoDB
│   ├── compliance/        # Vérification conformité
│   └── metriques/         # Calcul métriques
├── scripts/               # Scripts d'exemple
├── tests/                 # Tests unitaires
└── requirements.txt       # Dépendances
```

## 🔒 Conformité et Éthique

Le système respecte strictement :

- ✅ **RGPD** : Collecte uniquement depuis sources publiques
- ✅ **Éthique** : Respect de `robots.txt`, délais entre requêtes
- ✅ **Traçabilité** : Chaque information est liée à sa source
- ✅ **Pas de PII** : Aucune collecte d'informations personnelles sans consentement
- ✅ **Anti-Hallucination** : Citations obligatoires, validation des sources

## 📈 Métriques et Performance

Le système calcule automatiquement :

- Métriques NER (nombre d'entités, distribution)
- Métriques de classification (distribution des catégories)
- Métriques de qualité (longueur, complétude)
- Métriques RAG (score de confiance, nombre de sources)
- Métriques pipeline (débit, taux de succès)

## 🤝 Contribution

Les contributions sont les bienvenues ! Cependant, étant un side project, les réponses peuvent prendre du temps.

1. Fork le projet
2. Créez une branche (`git checkout -b feature/AmazingFeature`)
3. Committez vos changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## ⚠️ Avertissement

Ce projet est fourni à des fins **éducatives et de recherche**. Respectez toujours :
- Les lois locales sur la vie privée
- Les conditions d'utilisation des sources
- Le RGPD et les réglementations applicables

L'utilisation de ce système pour collecter des informations sur des individus privés sans consentement est strictement interdite.

## 📧 Contact

Pour toute question ou suggestion, n'hésitez pas à ouvrir une issue sur GitHub.

---

**Note** : Ce projet est un side project. Les mises à jour se font par périodes selon mes disponibilités. Merci de votre compréhension ! 🙏

