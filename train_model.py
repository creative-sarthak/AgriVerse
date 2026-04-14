import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
import os

# ==========================
# Configuration
# ==========================
DATASET_DIR = "dataset"
IMG_SIZE = (224, 224)
BATCH_SIZE = 8
EPOCHS = 15

# ==========================
# Data Generators
# ==========================
train_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2,
    rotation_range=15,
    zoom_range=0.1,
    horizontal_flip=True
)

val_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2
)

train_data = train_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="training"
)

val_data = val_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="validation"
)

# ==========================
# Save Class Indices (IMPORTANT)
# ==========================
with open("model/class_names.txt", "w") as f:
    for class_name in train_data.class_indices:
        f.write(class_name + "\n")

# ==========================
# Model Setup
# ==========================
base_model = MobileNetV2(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3)
)

# Freeze base model layers to retain pre-trained features
base_model.trainable = False

x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dropout(0.3)(x)   # prevents overfitting
x = Dense(64, activation="relu")(x)
output = Dense(train_data.num_classes, activation="softmax")(x)

model = Model(inputs=base_model.input, outputs=output)

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

# ==========================
# Train Model
# ==========================
history = model.fit(
    train_data,
    validation_data=val_data,
    epochs=EPOCHS
)

# ==========================
# Save Model
# ==========================
os.makedirs("model", exist_ok=True)
model.save("model/soil_model.keras")

# Save validation accuracy
val_accuracy = history.history["val_accuracy"][-1]
with open("model/model_metrics.txt", "w") as f:
    f.write(f"Validation Accuracy: {val_accuracy:.4f}")

print("✅ Model training complete and saved!")
print(f"📊 Final Validation Accuracy: {val_accuracy:.4f}")

# ==========================
# Dataset Statistics
# ==========================
print("\n📊 Dataset Summary")
print("Total Training Images:", train_data.samples)
print("Total Validation Images:", val_data.samples)
print("Number of Classes:", train_data.num_classes)

print("\n📁 Class-wise Training Distribution:")
for class_name, index in train_data.class_indices.items():
    count = train_data.classes.tolist().count(index)
    print(f"{class_name} : {count} images")