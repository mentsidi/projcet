# 🌾 AgriGuard — الحارس الزراعي

Système de détection intelligente des maladies agricoles (Riz, Sorgho, Tomate) par analyse d'image.

---

## Structure du projet

```
agriguard/
├── backend/
│   ├── app.py                  FastAPI — endpoint /predict
│   ├── utils.py                Chargement modèle, preprocessing, recommandations
│   └── model/
│       └── mobilenet_model.h5  Modèle MobileNet (à remplacer par le vrai fichier)
├── frontend/
│   └── streamlit_app.py        Interface Streamlit bilingue FR/AR
├── gradio_app.py               MVP Gradio bilingue
└── requirements.txt
```

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Lancement

### 1. Démarrer l'API FastAPI
```bash
cd backend
uvicorn app:application --reload --host 0.0.0.0 --port 8000
```

### 2. Lancer l'interface Streamlit
```bash
cd frontend
streamlit run streamlit_app.py
```
streamlit run frontend/front.py

### 3. Lancer l'interface Gradio (optionnel)
```bash
python gradio_app.py
```

---

## Modèle

Placer le fichier `mobilenet_model.h5` entraîné dans `backend/model/`.
Le modèle doit accepter des images `(224, 224, 3)` normalisées `[0, 1]` et produire 18 classes en sortie.

---

## Classes supportées (18)

| Culture | Maladie |
|---------|---------|
| Riz | Bacterial leaf blight, Brown spot, Leaf smut, Dead heart, Downy mildew, Hispa, Healthy |
| Sorgho | Blight, Common Rust, Gray Leaf Spot, Healthy |
| Tomate | Bacterial spot, Early blight, Late blight, Leaf Mold, Septoria leaf spot, Target Spot, Healthy |

---

## API

**POST** `/predict`

| Paramètre | Type | Description |
|-----------|------|-------------|
| fichier | File | Image JPG/PNG de la feuille |

**Réponse JSON :**
```json
{
  "classe": "Tomato___Early_blight",
  "confiance": 94.7,
  "traitement_fr": "Appliquer mancozèbe...",
  "traitement_ar": "استخدم مانكوزيب...",
  "conseils_preventifs": "Paillis autour des plants..."
}
```