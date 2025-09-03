# Chatbot de Visualisation de Données - Version Simplifiée

## 🎯 Objectif

Ce chatbot permet de créer des visualisations de données en langage naturel sans utiliser d'API externe comme OpenAI. Il utilise des techniques de machine learning classique (Random Forest) et une base de données vectorielle (ChromaDB) pour comprendre les demandes utilisateur.

## 🏗️ Architecture

### Composants principaux

1. **Interface Streamlit** (`app.py`) - Interface utilisateur web
2. **Processeur de requêtes NLP** (`src/nlp/query_processor.py`) - Classification ML des intentions
3. **Base de données ChromaDB** (`src/database/chromadb_manager.py`) - Stockage des schémas
4. **Générateur de graphiques** (`src/visualization/chart_generator.py`) - Création des visualisations
5. **Gestionnaire d'export** (`src/visualization/export_handler.py`) - Export en image/Excel
6. **Chatbot principal** (`src/chat/chatbot.py`) - Orchestration générale

### Fonctionnalités

✅ **Classification d'intention** avec Random Forest  
✅ **Recherche de similarité** avec ChromaDB  
✅ **6 types de graphiques** supportés  
✅ **Export multi-format** (PNG, JPG, SVG, PDF, HTML, Excel)  
✅ **Interface conversationnelle** intuitive  
✅ **Données d'exemple** pour tester  

## 🚀 Installation

\\\ash
# Cloner le projet
git clone [votre-repo]
cd chatbot-visualization-simple

# Installer les dépendances
pip install -r requirements.txt

# Télécharger les données NLTK (optionnel)
python -c \"import nltk; nltk.download('stopwords'); nltk.download('punkt')\"

# Lancer l'application
streamlit run app.py
\\\

## 📊 Types de visualisations supportées

| Type | Description | Colonnes requises |
|------|-------------|-------------------|
| 📊 Histogramme | Distribution des valeurs | 1 numérique |
| 📈 Ligne | Évolution temporelle | 1 date/catégorielle + 1 numérique |
| 📊 Barres | Comparaison catégories | 1 catégorielle + 1 numérique |
| 🔵 Nuage de points | Corrélation | 2 numériques |
| 🥧 Secteurs | Proportions | 1 catégorielle + 1 numérique |
| 📦 Boîte à moustaches | Distribution/Quartiles | 1 numérique (+ 1 catégorielle optionnelle) |

## 💬 Exemples de requêtes

- \"Montre-moi un histogramme des ventes\"
- \"Évolution temporelle des revenus\"
- \"Comparaison des ventes par région\"
- \"Relation entre prix et quantité\"
- \"Répartition par catégorie\"

## 🎛️ Comment ça marche

1. **Chargement des données** : CSV ou Excel via l'interface
2. **Analyse NLP** : Le modèle Random Forest classifie l'intention
3. **Recherche vectorielle** : ChromaDB trouve les schémas similaires
4. **Suggestions** : 3 visualisations proposées avec scores de confiance
5. **Génération** : Plotly crée le graphique interactif
6. **Export** : Sauvegarde en image, HTML ou Excel

## 🔧 Configuration

Modifiez `config/settings.py` pour ajuster :
- Seuil de confiance
- Paramètres du Random Forest
- Types de graphiques supportés
- Chemins d'export

## 📁 Structure du projet

\\\
chatbot-visualization-simple/
├── src/
│   ├── database/          # Gestion ChromaDB
│   ├── nlp/              # Traitement langage naturel
│   ├── visualization/     # Génération graphiques
│   ├── chat/             # Interface chatbot
│   └── utils/            # Utilitaires
├── config/               # Configuration
├── data/                 # Base de données ChromaDB
├── exports/              # Fichiers exportés
├── app.py               # Application principale
└── requirements.txt     # Dépendances
\\\

## 🤝 Contribution

Les contributions sont bienvenues ! Ouvrez une issue ou soumettez une pull request.

## 🎮 Utilisation

1. **Lancez l'application** : `streamlit run app.py`
2. **Chargez vos données** ou utilisez les données d'exemple
3. **Posez une question** en langage naturel
4. **Sélectionnez** parmi les 3 suggestions proposées
5. **Exportez** votre graphique au format souhaité

## ⚠️ Notes importantes

- **ChromaDB** : Base de données vectorielle pour la recherche de similarité
- **Random Forest** : Pas besoin d'API externe, modèle entraîné localement
- **Plotly** : Graphiques interactifs de haute qualité
- **Export flexible** : PNG, HTML, Excel selon vos besoins

## 🐛 Dépannage

- **Erreur kaleido** : Installez `pip install kaleido` pour l'export PNG
- **Erreur NLTK** : Les mots vides sont optionnels, le système a un fallback
- **Import Error** : Vérifiez que tous les fichiers sont bien créés

Enjoy your data visualization chatbot! 🚀
