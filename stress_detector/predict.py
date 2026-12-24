from pathlib import Path
import numpy as np
import tensorflow as tf

model_path = Path(__file__).resolve().parent / "stress_detector.keras"
image_path = Path(__file__).resolve().parent / "new_images" / "test_d1.jpeg"

model = tf.keras.models.load_model(model_path)

image = tf.keras.utils.load_img(
    image_path,
    target_size=(128,128),
    color_mode="grayscale"
)

image_array = tf.keras.utils.img_to_array(image)
image_array = np.expand_dims(image_array, axis=0)

prediction = model.predict(image_array)
predicted_index = np.argmax(prediction[0])

class_names = ["dilated", "normal"]
class_name = class_names[predicted_index]

if class_name == "dilated":
    class_name = "Stress Detected"
else:
    class_name = "No Stress Detected"
    
print(f"Predicted class: {class_name}")
