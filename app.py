import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image
import pandas as pd
import requests

from crop_data import crop_data
from season import get_season


# ================= WEATHER + LOCATION =================

API_KEY = "536fadbdd2ac47de2e68a5470fd4c307"


def get_user_city():
    try:
        res = requests.get("http://ip-api.com/json").json()
        return res["city"]
    except:
        return "Unknown"


def get_weather(city):
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}"
        data = requests.get(url).json()

        temp = round(data["main"]["temp"] - 273.15, 1)
        humidity = data["main"]["humidity"]
        condition = data["weather"][0]["main"]

        return temp, humidity, condition
    except:
        return None, None, None


# ================= UI =================

st.set_page_config(page_title="AgriVerse", page_icon="🌱", layout="wide")

st.title("🌱 AI Soil Advisory Dashboard")

# ================= LANGUAGE SELECT =================

language = st.sidebar.selectbox("🌐 Select Language", ["English", "हिंदी", "मराठी"])

# ================= TRANSLATIONS =================

translations = {
    # ================= APP =================
    "APP_TITLE": {
        "English": "🌱 AI Soil Advisory Dashboard",
        "हिंदी": "🌱 एआई मृदा सलाह डैशबोर्ड",
        "मराठी": "🌱 एआय माती सल्ला डॅशबोर्ड",
    },
    # ================= SIDEBAR =================
    "SELECT_LANGUAGE": {
        "English": "🌐 Select Language",
        "हिंदी": "🌐 भाषा चुनें",
        "मराठी": "🌐 भाषा निवडा",
    },
    "DETECTED_LOCATION": {
        "English": "📍 Detected Location",
        "हिंदी": "📍 स्थान",
        "मराठी": "📍 स्थान",
    },
    "LIVE_WEATHER": {
        "English": "🌦️ Live Weather",
        "हिंदी": "🌦️ वर्तमान मौसम",
        "मराठी": "🌦️ सध्याचे हवामान",
    },
    # ================= WEATHER =================
    "TEMP": {"English": "Temperature", "हिंदी": "तापमान", "मराठी": "तापमान"},
    "HUMIDITY": {"English": "Humidity", "हिंदी": "आर्द्रता", "मराठी": "आर्द्रता"},
    "WEATHER": {"English": "Weather", "हिंदी": "मौसम", "मराठी": "हवामान"},
    "CONDITION": {"English": "Condition", "हिंदी": "स्थिति", "मराठी": "स्थिती"},
    # ================= IMAGE =================
    "UPLOAD_IMAGE": {
        "English": "📤 Upload Soil Image",
        "हिंदी": "📤 मिट्टी की फोटो अपलोड करें",
        "मराठी": "📤 मातीचा फोटो अपलोड करा",
    },
    # ================= MODEL OUTPUT =================
    "SOIL_PROBABILITY": {
        "English": "📊 Soil Probability",
        "हिंदी": "📊 मिट्टी की संभावना",
        "मराठी": "📊 मातीची शक्यता",
    },
    "PRIMARY_SOIL": {
        "English": "Primary Soil",
        "हिंदी": "मुख्य मिट्टी",
        "मराठी": "मुख्य माती",
    },
    "SECONDARY_SOIL": {
        "English": "Secondary Soil",
        "हिंदी": "दूसरी मिट्टी",
        "मराठी": "दुसरी माती",
    },
    # ================= SOIL HEALTH =================
    "SOIL_HEALTH": {
        "English": "🌿 Soil Health",
        "हिंदी": "🌿 मिट्टी की गुणवत्ता",
        "मराठी": "🌿 मातीची गुणवत्ता",
    },
    "WATER": {"English": "Water", "हिंदी": "पानी", "मराठी": "पाणी"},
    "DRAINAGE": {"English": "Drainage", "हिंदी": "जल निकासी", "मराठी": "निचरा"},
    "FERTILITY": {"English": "Fertility", "हिंदी": "उर्वरता", "मराठी": "सुपीकता"},
    "TEXTURE": {"English": "Texture", "हिंदी": "बनावट", "मराठी": "रचना"},
    # ================= SOIL VALUES =================
    "HIGH": {"English": "High", "हिंदी": "उच्च", "मराठी": "जास्त"},
    "MEDIUM": {"English": "Medium", "हिंदी": "मध्यम", "मराठी": "मध्यम"},
    "LOW": {"English": "Low", "हिंदी": "कम", "मराठी": "कमी"},
    "BALANCED": {"English": "Balanced", "हिंदी": "संतुलित", "मराठी": "संतुलित"},
    "POOR": {"English": "Poor", "हिंदी": "कमज़ोर", "मराठी": "कमकुवत"},
    "GOOD": {"English": "Good", "हिंदी": "अच्छा", "मराठी": "चांगले"},
    "VERY_FAST": {"English": "Very Fast", "हिंदी": "बहुत तेज", "मराठी": "खूप जलद"},
    "MODERATE": {"English": "Moderate", "हिंदी": "मध्यम", "मराठी": "मध्यम"},
    "FINE_COMPACT": {
        "English": "Fine & Compact",
        "हिंदी": "महीन और सघन",
        "मराठी": "सूक्ष्म व घट्ट",
    },
    "SOFT_CRUMBLY": {
        "English": "Soft & Crumbly",
        "हिंदी": "नरम और भुरभुरी",
        "मराठी": "मऊ व भुसभुशीत",
    },
    "COARSE_GRAINY": {
        "English": "Coarse & Grainy",
        "हिंदी": "खुरदरी और दानेदार",
        "मराठी": "खडबडीत व दाणेदार",
    },
    "SMOOTH_POWDERY": {
        "English": "Smooth & Powdery",
        "हिंदी": "मुलायम और पाउडर जैसी",
        "मराठी": "गुळगुळीत व पावडरी",
    },
    # ================= ADVICE =================
    "SOIL_MANAGEMENT": {
        "English": "🧑‍🌾 Soil Management Advice",
        "हिंदी": "🧑‍🌾 मिट्टी प्रबंधन सलाह",
        "मराठी": "🧑‍🌾 माती व्यवस्थापन सल्ला",
    },
    "FARMING_RECOMMENDATIONS": {
        "English": "🌱 Farming Recommendations",
        "हिंदी": "🌱 खेती की सिफारिशें",
        "मराठी": "🌱 शेतीसाठी शिफारसी",
    },
    "FERTILIZER": {"English": "Fertilizer", "हिंदी": "उर्वरक", "मराठी": "खत"},
    "IRRIGATION": {"English": "Irrigation", "हिंदी": "सिंचाई", "मराठी": "सिंचन"},
    # ================= ENVIRONMENT =================
    "ENVIRONMENTAL_CONDITIONS": {
        "English": "🌦️ Environmental Conditions",
        "हिंदी": "🌦️ पर्यावरणीय स्थिति",
        "मराठी": "🌦️ पर्यावरणीय स्थिती",
    },
    # ================= CROPS =================
    "RECOMMENDED_CROPS": {
        "English": "🌾 Recommended Crops",
        "हिंदी": "🌾 अनुशंसित फसलें",
        "मराठी": "🌾 शिफारस केलेली पिके",
    },
    "SUMMER": {"English": "SUMMER", "हिंदी": "ग्रीष्म", "मराठी": "उन्हाळा"},
    "WINTER": {"English": "WINTER", "हिंदी": "सर्दी", "मराठी": "हिवाळा"},
    "MONSOON": {"English": "MONSOON", "हिंदी": "मानसून", "मराठी": "पावसाळा"},
    # ================= FOOTER =================
    "FOOTER": {
        "English": "AgriVerse - AI Soil Analysis Dashboard | Developed by Sarthak, Sakshi, Sanika and Om",
        "हिंदी": "AgriVerse - एआई मिट्टी विश्लेषण डैशबोर्ड | विकसित किया गया: Sarthak, Sakshi, Sanika और Om",
        "मराठी": "AgriVerse - एआय माती विश्लेषण डॅशबोर्ड | विकसित: Sarthak, Sakshi, Sanika आणि Om",
    },
}


def t(key):
    return translations[key][language]


# ----------- GLOBAL UI STYLE -----------

st.markdown(
    """
<style>

.dashboard-card{
background:#111827;
padding:20px;
border-radius:14px;
margin-top:10px;
box-shadow:0px 6px 18px rgba(0,0,0,0.4);
border:1px solid rgba(255,255,255,0.05);
}

.card-title{
font-size:18px;
font-weight:600;
margin-bottom:10px;
}

.crop-pill{
background:#1f2937;
padding:10px 14px;
border-radius:8px;
margin:6px 0px;
}

.env-item{
padding:6px 0px;
font-size:16px;
}

</style>
""",
    unsafe_allow_html=True,
)

# ================= LOCATION + WEATHER =================

city = get_user_city()
temp, humidity, condition = get_weather(city)

st.sidebar.header(t("DETECTED_LOCATION"))
st.sidebar.write(city)

if temp:
    st.sidebar.header(t("LIVE_WEATHER"))
    st.sidebar.write(f"🌡 {t('TEMP')}: {temp} °C")
    st.sidebar.write(f"💧 {t('HUMIDITY')}: {humidity}%")
    st.sidebar.write(f"☁ {t('WEATHER')}: {condition}")


# ================= SOIL INFO =================

soil_health = {
    "clay": {
        "water": "HIGH",
        "drainage": "POOR",
        "fertility": "MEDIUM",
        "texture": "FINE_COMPACT",
    },
    "loamy": {
        "water": "BALANCED",
        "drainage": "GOOD",
        "fertility": "HIGH",
        "texture": "SOFT_CRUMBLY",
    },
    "sandy": {
        "water": "LOW",
        "drainage": "VERY_FAST",
        "fertility": "LOW",
        "texture": "COARSE_GRAINY",
    },
    "silt": {
        "water": "MEDIUM",
        "drainage": "MODERATE",
        "fertility": "HIGH",
        "texture": "SMOOTH_POWDERY",
    },
}

soil_advice = {
    "clay": {
        "fertilizer": "Use organic compost and gypsum.",
        "irrigation": "Irrigate slowly and avoid waterlogging.",
    },
    "loamy": {
        "fertilizer": "Balanced NPK fertilizer or manure.",
        "irrigation": "Moderate regular irrigation.",
    },
    "sandy": {
        "fertilizer": "Nitrogen-rich fertilizer + organic matter.",
        "irrigation": "Frequent light watering needed.",
    },
    "silt": {
        "fertilizer": "Use compost + phosphorus fertilizer.",
        "irrigation": "Moderate watering to avoid compaction.",
    },
}


def weather_based_crops(soil, temp, humidity, season):

    crops = crop_data[soil][season]

    extra = []

    if temp and temp > 32:
        extra.append("Millets (heat tolerant)")

    if humidity and humidity > 70:
        extra.append("Rice (humidity suitable)")

    if temp and temp < 20:
        extra.append("Wheat (cool climate suitable)")

    return crops + extra


# ================= LOAD MODEL =================


@st.cache_resource
def load_model():
    return tf.keras.models.load_model("model/soil_model.keras")


model = load_model()

with open("model/class_names.txt") as f:
    class_names = [line.strip() for line in f.readlines()]


uploaded_file = st.file_uploader(t("UPLOAD_IMAGE"))

if uploaded_file:

    col1, col2 = st.columns([1, 1])

    img = Image.open(uploaded_file).convert("RGB")

    with col1:
        st.image(img, caption=t("UPLOAD_IMAGE"), use_container_width=True)

    img = img.resize((224, 224))
    img_array = np.array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    preds = model.predict(img_array)[0]
    sorted_idx = np.argsort(preds)[::-1]

    df = pd.DataFrame(
        {
            "Soil": [class_names[i].upper() for i in sorted_idx],
            "Confidence": [preds[i] * 100 for i in sorted_idx],
        }
    )

    with col2:
        st.subheader(t("SOIL_PROBABILITY"))
        st.bar_chart(df.set_index("Soil"))

    top_class = class_names[sorted_idx[0]]
    second_class = class_names[sorted_idx[1]]

    st.markdown(
        f"""
    <div style="
    background:linear-gradient(90deg,#4CAF50,#81C784);
    padding:20px;
    border-radius:15px;
    color:white;
    font-size:22px;
    font-weight:600;
    text-align:center;">
    🌱 {t("PRIMARY_SOIL")}: {top_class.upper()} ({preds[sorted_idx[0]]*100:.2f}%)
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.info(
        f"🔎 {t('SECONDARY_SOIL')}: {second_class.upper()} ({preds[sorted_idx[1]]*100:.2f}%)"
    )

    # ================= SOIL HEALTH =================

    st.subheader(t("SOIL_HEALTH"))

    h = soil_health[top_class]

    c1, c2, c3, c4 = st.columns(4)

    def soil_card(title, value, icon):
        st.markdown(
            f"""
        <div class="dashboard-card" style="text-align:center">
        <div class="card-title">{icon} {title}</div>
        <h3>{t(value)}</h3>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with c1:
        soil_card(t("WATER"), h["water"], "💧")

    with c2:
        soil_card(t("DRAINAGE"), h["drainage"], "🚰")

    with c3:
        soil_card(t("FERTILITY"), h["fertility"], "🌾")

    with c4:
        soil_card(t("TEXTURE"), h["texture"], "🪨")

    # ================= ADVICE =================

    a = soil_advice[top_class]

    st.subheader(t("SOIL_MANAGEMENT"))

    st.markdown(
        f"""
<div class="dashboard-card">
<div class="card-title">{t("FARMING_RECOMMENDATIONS")}</div>

<p>🌿 <b>{t("FERTILIZER")}:</b> {a["fertilizer"]}</p>
<p>💦 <b>{t("IRRIGATION")}:</b> {a["irrigation"]}</p>

</div>
""",
        unsafe_allow_html=True,
    )

    # ================= ENVIRONMENT =================

    st.subheader(t("ENVIRONMENTAL_CONDITIONS"))

    st.markdown(
        f"""
<div class="dashboard-card">

<div class="env-item">🌡 <b>{t("TEMP")}:</b> {temp} °C</div>
<div class="env-item">💧 <b>{t("HUMIDITY")}:</b> {humidity}%</div>
<div class="env-item">☁ <b>{t("WEATHER")}:</b> {condition}</div>

</div>
""",
        unsafe_allow_html=True,
    )

    # ================= CROPS =================

    season = get_season()

    crops = weather_based_crops(top_class, temp, humidity, season)

    st.subheader(f"{t('RECOMMENDED_CROPS')} ({t(season.upper())})")

    crop_html = '<div class="dashboard-card">'

    for c in crops:
        crop_html += f'<div class="crop-pill">🌱 {c}</div>'

    crop_html += "</div>"

    st.markdown(crop_html, unsafe_allow_html=True)

st.markdown("---")
st.caption(t("FOOTER"))
