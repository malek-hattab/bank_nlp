## 📓 Notebook d’entraînement et d’évaluation (Google Colab)

Le notebook complet d’entraînement et d’analyse du système NLP est disponible dans le dépôt :

📁 `notebooks/NLP_BANK`

Ce notebook couvre l’ensemble de la partie Machine Learning, notamment :

- Analyse exploratoire des données (EDA)
- Identification du déséquilibre des classes
- Gestion du déséquilibre à l’aide des *class weights*
- Entraînement de modèles supervisés pour l’analyse de sentiment
- Validation et évaluation des performances
- Mesures utilisées : Accuracy, Precision, Recall, F1-score
- Comparaison des performances entre les phases d’entraînement et de validation

Ce notebook constitue la référence principale pour la partie modélisation et expérimentation.

---

## 🌐 Déploiement Cloud (Microsoft Azure)

L’API d’analyse NLP a été déployée sur **Microsoft Azure** en utilisant **Azure Container Apps**.

### 🔗 API publique

- Interface Swagger (documentation interactive) :  
  https://bank-nlp-api.whiteflower-49131d93.francecentral.azurecontainerapps.io/docs

- Endpoint principal :
   POST /analyze


Cet endpoint reçoit un message client et retourne :
- le sentiment
- l’émotion
- l’intention
- le score de risque
- la réponse générée par le chatbot bancaire

---

### 🖥️ Interface utilisateur (Streamlit)

Deux déploiements de l’interface Streamlit ont été réalisés :

- **Streamlit Cloud** (preuve de déploiement externe) :  
  https://banknlp-oqic557jsnczkudeem2fkk.streamlit.app/

- **Azure Container Apps** (intégration complète avec l’API) :  
  https://bank-nlp-ui.whiteflower-49131d93.francecentral.azurecontainerapps.io

⚠️ L’interface Streamlit consomme directement l’API NLP déployée sur Azure.
