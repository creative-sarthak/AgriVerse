import tensorflow as tf
import numpy as np
from tensorflow.keras.preprocessing import image
from crop_data import crop_data
from season import get_season

# ==========================
# Load Model
# ==========================
model = tf.keras.models.load_model("model/soil_model.keras")

# Load class names dynamically
with open("model/class_names.txt") as f:
    class_names = [line.strip() for line in f.readlines()]

# ==========================
# Load Image
# ==========================
img = image.load_img("test_image.jpg", target_size=(224, 224))
img_array = image.img_to_array(img) / 255.0
img_array = np.expand_dims(img_array, axis=0)

# ==========================
# Predict
# ==========================
predictions = model.predict(img_array)
predicted_class = class_names[np.argmax(predictions)]
confidence = float(np.max(predictions) * 100)

print("🌱 Predicted Soil Type:", predicted_class.upper())
print(f"📊 Confidence: {confidence:.2f}%")

if confidence < 60:
    print("❌ This image does not appear to be soil.")
elif confidence < 75:
    print("⚠️ Low confidence prediction. Soil may be mixed or unclear.")

print("\n📊 Detailed Probabilities:")
for i, cls in enumerate(class_names):
    print(f"{cls.upper()} : {predictions[0][i]*100:.2f}%")

# ==========================
# Crop Recommendation
# ==========================
if confidence >= 60:
    season = get_season()
    recommended_crops = crop_data[predicted_class][season]

    print(f"\n🌦️ Current Season: {season.upper()}")
    print("🌾 Recommended Crops:")
    for crop in recommended_crops:
        print("-", crop)