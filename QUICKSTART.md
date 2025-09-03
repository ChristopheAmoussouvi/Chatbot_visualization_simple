# 🚀 Guide de Démarrage Rapide

## 🎯 Objectif
Créer des visualisations de données en langage naturel sans API externe, en utilisant Random Forest et ChromaDB.

## ⚡ Démarrage Express

### Option 1: Script Automatique (Recommandé)
\\\ash
# Installation automatique
python install.py

# Test des composants
python demo.py

# Lancement de l'interface web
streamlit run app.py
\\\

### Option 2: Windows Script
\\\cmd
# Double-cliquez sur start.bat
# ou en ligne de commande:
start.bat
\\\

### Option 3: Manuel
\\\ash
# Installation des dépendances
pip install -r requirements.txt

# Lancement
streamlit run app.py
\\\

## 📊 Première Utilisation

1. **Lancez l'application** : L'interface s'ouvre sur http://localhost:8501

2. **Chargez des données** :
   - Cliquez sur \"🎲 Utiliser des données d'exemple\" (recommandé pour tester)
   - Ou uploadez votre fichier CSV/Excel

3. **Posez une question** :
   - \"Montre-moi un histogramme des ventes\"
   - \"Évolution temporelle des revenus\"
   - \"Comparaison par région\"

4. **Sélectionnez un graphique** parmi les 3 suggestions

5. **Exportez** au format souhaité (PNG, HTML, Excel)

## 🔧 Résolution de Problèmes

### Erreur d'import ChromaDB
\\\ash
pip install chromadb --upgrade
\\\

### Erreur kaleido (export PNG)
\\\ash
pip install kaleido
\\\

### Erreur NLTK
Les mots vides NLTK sont optionnels, le système a un fallback.

### Import Error
Vérifiez que vous êtes dans le bon dossier et que tous les fichiers existent.

## 📁 Structure Projet
\\\
chatbot-visualization-simple/
├── app.py              # 🌐 Interface Streamlit
├── demo.py             # 🧪 Test des composants  
├── install.py          # ⚙️  Installation auto
├── start.bat           # 🚀 Démarrage Windows
├── requirements.txt    # 📦 Dépendances
├── src/
│   ├── chat/chatbot.py         # 🤖 Chatbot principal
│   ├── nlp/query_processor.py  # 🧠 Random Forest NLP
│   ├── database/chromadb_manager.py  # 🗄️  Base vectorielle
│   ├── visualization/chart_generator.py  # 📊 Génération graphiques
│   └── visualization/export_handler.py   # 💾 Export fichiers
└── config/settings.py  # ⚙️  Configuration
\\\

## 🎮 Exemples de Requêtes

### Histogrammes
- \"Histogramme des ventes\"
- \"Distribution des prix\"
- \"Répartition des âges\"

### Évolution Temporelle  
- \"Évolution des revenus\"
- \"Tendance mensuelle\"
- \"Graphique temporel des coûts\"

### Comparaisons
- \"Comparaison par région\"
- \"Ventes par catégorie\"
- \"Performance par équipe\"

### Corrélations
- \"Relation prix vs ventes\"
- \"Corrélation âge salaire\"
- \"Nuage de points revenus dépenses\"

## 🔬 Fonctionnalités Avancées

### Types de Graphiques (6)
- 📊 **Histogramme** : Distribution valeurs
- 📈 **Ligne** : Évolution temporelle  
- 📊 **Barres** : Comparaison catégories
- 🔵 **Nuage points** : Corrélations
- 🥧 **Secteurs** : Proportions
- 📦 **Boîtes** : Quartiles/Outliers

### Export Multi-Format
- **PNG/JPG/SVG/PDF** : Images statiques
- **HTML** : Interactif (toujours disponible)
- **Excel** : Données + config + stats

### Intelligence Artificielle
- **Random Forest** : Classification intention (pas d'API)
- **ChromaDB** : Recherche similarité vectorielle
- **3 suggestions** : Classées par confiance
- **Auto-configuration** : Colonnes détectées automatiquement

## 🎯 Cas d'Usage

### 📈 Business Intelligence
- Tableaux de bord rapides
- Analyse tendances
- Comparaisons KPI

### 🔍 Exploration Données
- Découverte patterns
- Détection anomalies
- Corrélations variables

### 📊 Reporting
- Visualisations clients
- Présentations rapides
- Export multi-format

## 📞 Support

### Logs
Vérifiez le dossier \logs/\ pour le debugging.

### Tests
\\\ash
python tests/test_chatbot.py
\\\

### Configuration
Modifiez \config/settings.py\ pour personnaliser.

---

**🚀 Prêt à visualiser vos données en langage naturel !**

*Pour plus d'infos, consultez README.md*
