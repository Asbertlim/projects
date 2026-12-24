import tensorflow as tf
from tensorflow.keras import layers, models
import numpy as np
import matplotlib.pyplot as plt

print(tf.keras)

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

TRAIN_DIR = BASE_DIR / "datasets" / "train"
VAL_DIR = BASE_DIR / "datasets" / "validation"
TEST_DIR = BASE_DIR / "datasets" / "test"


IMG_SIZE = (128, 128)
BATCH_SIZE = 32

train_ds = tf.keras.utils.image_dataset_from_directory(
    TRAIN_DIR,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode="grayscale",
    class_names=["dilated", "normal"],
    seed=42
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    VAL_DIR,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode="grayscale",
    class_names=["dilated", "normal"],
    seed=42
)

test_ds = tf.keras.utils.image_dataset_from_directory(
    TEST_DIR,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode="grayscale",
    class_names=["dilated", "normal"],
    shuffle=False
)

data_augmentation = models.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.03)
])

model = models.Sequential([

    layers.Input(shape=(128, 128, 1)),

    data_augmentation,

    layers.Rescaling(1./255),

    layers.Conv2D(32, (3,3), activation="relu"),
    layers.MaxPooling2D((2,2)),

    layers.Conv2D(64, (3,3), activation="relu"),
    layers.MaxPooling2D((2,2)),

    layers.Conv2D(128, (3,3), activation="relu"),
    layers.MaxPooling2D((2,2)),

    layers.Flatten(),
    layers.Dense(128, activation="relu"),
    layers.Dropout(0.3),

    layers.Dense(2, activation="softmax")
])

model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=3
)

model.save("stress_detector.keras")

# test_loss, test_acc = model.evaluate(test_ds)
# print(f"Test accuracy: {test_acc}")


# plt.plot(history.history["accuracy"], label="Training Accuracy")
# plt.plot(history.history["val_accuracy"], label="Validation Accuracy")

# plt.xlabel("Epoch")
# plt.ylabel("Accuracy")
# plt.title("CNN Training Performance")

# plt.legend()
# plt.show()