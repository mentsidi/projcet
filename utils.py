import numpy as np
import io
import os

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


def charger_modele(chemin_modele: str):
    """Charge le modèle Keras depuis le chemin donné. Retourne None si échec."""
    try:
        from tensorflow.keras.models import load_model
        modele = load_model(chemin_modele)
        print(f"[AgriGuard] Modèle chargé : {chemin_modele}")
        return modele
    except Exception as e:
        print(f"[AgriGuard] Impossible de charger le modèle : {e}")
        return None


def preparer_image(contenu_bytes: bytes):
    """
    Accepte les bytes bruts d'une image (venant de FastAPI UploadFile.read())
    et retourne un tableau numpy prêt pour la prédiction (1, 224, 224, 3).
    """
    from tensorflow.keras.preprocessing import image as keras_image
    img = keras_image.load_img(io.BytesIO(contenu_bytes), target_size=(224, 224))
    tableau = keras_image.img_to_array(img)
    tableau = np.expand_dims(tableau, axis=0)
    tableau = tableau / 255.0
    return tableau


def obtenir_recommandations(nom_classe: str) -> dict:
    """Retourne le dict de recommandations pour une classe donnée."""
    return recommandations_par_classe.get(
        nom_classe,
        {
            "traitement_fr": "Classe inconnue. Consultez un agronome.",
            "traitement_ar": "فئة غير معروفة. استشر مهندسًا زراعيًا.",
            "conseils_preventifs": "Consultez un agronome local.",
        },
    )