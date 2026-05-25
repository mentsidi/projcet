"""
AgriGuard — Backend FastAPI avec logs de diagnostic
Lancer : uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
"""

import numpy as np
import io
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from tensorflow.keras.models import load_model
from tensorflow.keras.applications.mobilenet import preprocess_input
from PIL import Image as PILImage

# ---------------------------------------------------------------------------
# Listes des classes
# ---------------------------------------------------------------------------
classes = [
    "Rice_Bacterial_leaf_blight",
    "Rice_Brown_spot",
    "Rice_Leaf_smut",
    "Rice_dead_heart",
    "Rice_downy_mildew",
    "Rice_healthy",
    "Rice_hispa",
    "Sorghum_Blight",
    "Sorghum_Common_Rust",
    "Sorghum_Gray_Leaf_Spot",
    "Sorghum_Healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Target_Spot",
    "Tomato___healthy",
]

recommandations_par_classe = {
    "Rice_Bacterial_leaf_blight": {
        "traitement_fr": "Utilisez un fongicide cuprique antibactérien. Évitez l'irrigation par aspersion et brûlez les résidus de plantes infectées.",
        "traitement_ar": "استخدم مبيدًا نحاسيًا مضادًا للبكتيريا. تجنّب الري بالرش، وقم بحرق بقايا النباتات المصابة.",
        "conseils_preventifs": "Rotation culturale, drainage du sol, semences résistantes."
    },
    "Rice_Brown_spot": {
        "traitement_fr": "Utilisez du mancozèbe ou du propiconazole. Retirez les feuilles inférieures infectées.",
        "traitement_ar": "استخدم مبيد مانكوزيب أو بروبيكونازول. قم بإزالة الأوراق السفلية المصابة.",
        "conseils_preventifs": "Évitez l'excès d'azote, utilisez des semences traitées."
    },
    "Rice_Leaf_smut": {
        "traitement_fr": "Traitez les semences avec du trichoderma, puis pulvérisez du chlorothalonil sur les feuilles.",
        "traitement_ar": "عالج البذور بمستحضر التريكوديرما، ثم رش مبيد كلوروثالونيل على الأوراق.",
        "conseils_preventifs": "Utilisez des variétés résistantes, pratiquez la rotation culturale."
    },
    "Rice_dead_heart": {
        "traitement_fr": "Utilisez un insecticide de contact comme le chlorpyrifos et installez des pièges lumineux.",
        "traitement_ar": "استخدم مبيدًا حشريًا بالملامسة مثل كلوربيريفوس، وضع مصائد ضوئية لمكافحة اليرقات.",
        "conseils_preventifs": "Surveillez les papillons avec des pièges, détruisez les résidus de récolte."
    },
    "Rice_downy_mildew": {
        "traitement_fr": "Utilisez de l'azoxystrobine ou du métalaxyl, évitez l'humidité prolongée sur les feuilles.",
        "traitement_ar": "استخدم مبيدات مثل أزوكسيستروبين أو ميتالاكسيل، وتجنّب بقاء الماء على الأوراق.",
        "conseils_preventifs": "Améliorez le drainage, espacez les plantations pour l'aération."
    },
    "Rice_hispa": {
        "traitement_fr": "Utilisez de l'imidaclopride, installez des pièges lumineux, retirez les feuilles endommagées.",
        "traitement_ar": "استخدم مبيد إيميداكلوبريد، مع تركيب مصائد ضوئية، وإزالة الأوراق المتضررة يدويًا.",
        "conseils_preventifs": "Nettoyez les mauvaises herbes, utilisez la rotation culturale."
    },
    "Rice_healthy": {
        "traitement_fr": "Aucun traitement nécessaire, la plante est saine.",
        "traitement_ar": "لا حاجة لأي علاج، النبات سليم وبحالة جيدة.",
        "conseils_preventifs": "Continuez les soins réguliers, irrigation optimale, surveillance périodique."
    },
    "Sorghum_Blight": {
        "traitement_fr": "Utilisez des fongicides cupriques ou du mancozèbe, évitez l'irrigation par aspersion.",
        "traitement_ar": "استخدم مبيدات نحاسية أو مانكوزيب، وتجنّب الري بالرش.",
        "conseils_preventifs": "Rotation culturale, semences résistantes, destruction des résidus."
    },
    "Sorghum_Common_Rust": {
        "traitement_fr": "Utilisez du propiconazole ou de l'azoxystrobine, retirez les feuilles très infectées.",
        "traitement_ar": "استخدم مبيد بروبيكونازول أو أزوكسيستروبين، وقم بإزالة الأوراق شديدة الإصابة.",
        "conseils_preventifs": "Évitez la surdensité, utilisez des variétés tolérantes."
    },
    "Sorghum_Gray_Leaf_Spot": {
        "traitement_fr": "Utilisez du chlorothalonil ou du trifloxystrobine, évitez l'humidité prolongée.",
        "traitement_ar": "استخدم مبيد كلوروثالونيل أو تريفلوكسيستروبين، وتجنّب بقاء الرطوبة على الأوراق لفترة طويلة.",
        "conseils_preventifs": "Labourez après récolte, rotation culturale de 2 ans minimum."
    },
    "Sorghum_Healthy": {
        "traitement_fr": "Aucun traitement nécessaire, la plante est en bonne santé.",
        "traitement_ar": "لا حاجة لأي علاج، النبات في حالة صحية جيدة.",
        "conseils_preventifs": "Entretien régulier, irrigation adaptée, surveillance continue."
    },
    "Tomato___Bacterial_spot": {
        "traitement_fr": "Pulvérisez un fongicide cuprique antibactérien, évitez l'irrigation par aspersion, détruisez les feuilles infectées.",
        "traitement_ar": "رش مبيدًا نحاسيًا مضادًا للبكتيريا، وتجنّب الري بالرش، وقم بإتلاف الأوراق المصابة.",
        "conseils_preventifs": "Rotation culturale 3 ans, semences certifiées, désinfection du matériel."
    },
    "Tomato___Early_blight": {
        "traitement_fr": "Utilisez du mancozèbe ou du chlorothalonil, retirez les feuilles inférieures, évitez de mouiller le feuillage.",
        "traitement_ar": "استخدم مانكوزيب أو كلوروثالونيل، مع إزالة الأوراق السفلية، وتجنّب تبليل الأوراق أثناء الري.",
        "conseils_preventifs": "Paillage, espacement des plants, arrosage goutte à goutte."
    },
    "Tomato___Late_blight": {
        "traitement_fr": "Traitement urgent avec métalaxyl + mancozèbe, retirez et détruisez les plants sévèrement infectés.",
        "traitement_ar": "علاج فوري باستخدام ميتالاكسيل مع مانكوزيب، مع إزالة النباتات شديدة الإصابة وإتلافها.",
        "conseils_preventifs": "Évitez l'humidité nocturne, aérez les serres, rotation culturale stricte."
    },
    "Tomato___Leaf_Mold": {
        "traitement_fr": "Utilisez de l'azoxystrobine ou du chlorothalonil, améliorez la ventilation sous serre.",
        "traitement_ar": "استخدم أزوكسيستروبين أو كلوروثالونيل، مع تحسين التهوية داخل البيت المحمي.",
        "conseils_preventifs": "Réduisez l'humidité, espacez les plants, arrosez le matin."
    },
    "Tomato___Septoria_leaf_spot": {
        "traitement_fr": "Utilisez du chlorothalonil ou du propiconazole, retirez et détruisez les feuilles infectées.",
        "traitement_ar": "استخدم كلوروثالونيل أو بروبيكونازول، وقم بإزالة الأوراق المصابة والتخلّص منها.",
        "conseils_preventifs": "Rotation culturale, destruction des résidus, paillage propre."
    },
    "Tomato___Target_Spot": {
        "traitement_fr": "Utilisez de l'azoxystrobine ou du difénoconazole, retirez les feuilles sévèrement infectées.",
        "traitement_ar": "استخدم أزوكسيستروبين أو ديفينوكونازول، مع إزالة الأوراق شديدة الإصابة.",
        "conseils_preventifs": "Évitez l'irrigation par aspersion, maintenez une bonne aération."
    },
    "Tomato___healthy": {
        "traitement_fr": "Aucun traitement nécessaire, la tomate est saine.",
        "traitement_ar": "لا حاجة للعلاج، نبات الطماطم سليم.",
        "conseils_preventifs": "Soins réguliers, irrigation équilibrée, surveillance des premiers symptômes."
    },
}

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI(title="AgriGuard API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Chargement modèle
MODEL_PATH = "backend/model/mobilenet_model.h5"
modele = None
try:
    modele = load_model(MODEL_PATH)
    print(f"[AgriGuard] ✅ Modèle chargé : {MODEL_PATH}")
    print(f"[AgriGuard] Input shape attendu : {modele.input_shape}")
except Exception as e:
    print(f"[AgriGuard] ❌ Modèle non chargé : {e}")


def preparer_image_v1(contenu_bytes: bytes):
    """Normalisation /255 (rescale=1/255 dans ImageDataGenerator)"""
    img = PILImage.open(io.BytesIO(contenu_bytes)).convert("RGB")
    img = img.resize((224, 224))
    arr = np.array(img, dtype=np.float32)
    arr = arr / 255.0
    return np.expand_dims(arr, axis=0)


def preparer_image_v2(contenu_bytes: bytes):
    """Normalisation MobileNet officielle (preprocess_input, valeurs entre -1 et 1)"""
    img = PILImage.open(io.BytesIO(contenu_bytes)).convert("RGB")
    img = img.resize((224, 224))
    arr = np.array(img, dtype=np.float32)
    arr = preprocess_input(arr)   # (x / 127.5) - 1.0
    return np.expand_dims(arr, axis=0)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/")
def racine():
    return {"message": "AgriGuard API opérationnelle", "modele_charge": modele is not None}

@app.get("/health")
def sante():
    return {"status": "ok", "modele": "chargé" if modele is not None else "absent"}


@app.post("/predict")
async def predire(fichier: UploadFile = File(...)):
    contenu = await fichier.read()

    if modele is None:
        raise HTTPException(status_code=503, detail="Modèle non chargé")

    # ── Tester les DEUX normalisations et logger les résultats ──────────────
    img_v1 = preparer_image_v1(contenu)   # /255
    img_v2 = preparer_image_v2(contenu)   # preprocess_input MobileNet

    pred_v1 = modele.predict(img_v1, verbose=0)[0]
    pred_v2 = modele.predict(img_v2, verbose=0)[0]

    idx_v1 = int(np.argmax(pred_v1))
    idx_v2 = int(np.argmax(pred_v2))

    print("\n" + "="*60)
    print(f"  Fichier : {fichier.filename}")
    print(f"  [/255]          → classe={classes[idx_v1]:35s} conf={pred_v1[idx_v1]*100:.1f}%")
    print(f"  [preprocess]    → classe={classes[idx_v2]:35s} conf={pred_v2[idx_v2]*100:.1f}%")
    print(f"  Top-3 /255      : {sorted(enumerate(pred_v1), key=lambda x: -x[1])[:3]}")
    print(f"  Top-3 preprocess: {sorted(enumerate(pred_v2), key=lambda x: -x[1])[:3]}")
    print("="*60 + "\n")

    # ── Choisir la normalisation qui donne la plus haute confiance ──────────
    if pred_v1[idx_v1] >= pred_v2[idx_v2]:
        indice_classe = idx_v1
        confiance     = float(pred_v1[idx_v1])
        methode       = "rescale_255"
    else:
        indice_classe = idx_v2
        confiance     = float(pred_v2[idx_v2])
        methode       = "mobilenet_preprocess"

    classe_predite  = classes[indice_classe]
    recommandations = recommandations_par_classe.get(classe_predite, {
        "traitement_fr": "Classe inconnue.",
        "traitement_ar": "فئة غير معروفة.",
        "conseils_preventifs": "Consultez un agronome."
    })

    return {
        "classe":            classe_predite,
        "confiance":         round(confiance * 100, 2),
        "traitement_fr":     recommandations["traitement_fr"],
        "traitement_ar":     recommandations["traitement_ar"],
        "conseils_preventifs": recommandations["conseils_preventifs"],
        "debug_methode":     methode,
        "debug_v1_classe":   classes[idx_v1],
        "debug_v1_conf":     round(float(pred_v1[idx_v1]) * 100, 2),
        "debug_v2_classe":   classes[idx_v2],
        "debug_v2_conf":     round(float(pred_v2[idx_v2]) * 100, 2),
    }