
import streamlit as st
import tensorflow as tf
import numpy as np
import requests
import zipfile
import io
from PIL import Image

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Stress Detector",
    page_icon="👁️",
    layout="centered"
)

# ==========================================
# 2. CONFIGURATION
# ==========================================

MODEL_URL = (
    "https://github.com/Asbertlim/projects/releases/download/v1.0/stress_detector.zip"
)

CLASS_NAMES = ["dilated", "normal"]

# Set this to True if your training code divided
# image pixel values by 255 before feeding them
# into the CNN.
#
# Set False if your model already contains a
# Rescaling(1./255) layer.
NORMALIZE_IMAGES = True


# ==========================================
# 3. DOWNLOAD AND LOAD MODEL
# ==========================================


import tempfile
import os

@st.cache_resource
def load_model():

    response = requests.get(MODEL_URL, timeout=120)
    response.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(response.content)) as zip_file:

        keras_files = [
            name for name in zip_file.namelist()
            if name.endswith(".keras")
        ]

        if not keras_files:
            raise ValueError("No .keras model found in ZIP file.")

        model_bytes = zip_file.read(keras_files[0])

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".keras",
            delete=False
        ) as temp_file:

            temp_file.write(model_bytes)
            temp_path = temp_file.name

        model = tf.keras.models.load_model(
            temp_path,
            compile=False
        )

        return model

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)



# ==========================================
# 4. IMAGE PREPROCESSING
# ==========================================

def preprocess_image(image, model):

    # Get expected dimensions from the CNN
    input_shape = model.input_shape

    height = input_shape[1]
    width = input_shape[2]
    channels = input_shape[3]

    # Convert image into RGB or grayscale
    if channels == 1:
        image = image.convert("L")
    else:
        image = image.convert("RGB")

    # Resize to model input dimensions
    image = image.resize((width, height))

    # Convert image to NumPy array
    image_array = np.array(image, dtype=np.float32)

    # Add channel dimension for grayscale
    if channels == 1:
        image_array = np.expand_dims(image_array, axis=-1)

    # Normalize pixel values
    if NORMALIZE_IMAGES:
        image_array = image_array / 255.0

    # Add batch dimension
    image_array = np.expand_dims(image_array, axis=0)

    return image_array


# ==========================================
# 5. MAKE PREDICTION
# ==========================================

def predict_image(image, model):

    processed_image = preprocess_image(image, model)

    prediction = model.predict(
        processed_image,
        verbose=0
    )

    prediction = np.array(prediction)

    # Binary classification with sigmoid output
    if prediction.shape[-1] == 1:

        # For alphabetical class order:
        # index 0 = dilated
        # index 1 = normal
        normal_probability = float(prediction[0][0])

        probabilities = {
            "dilated": 1.0 - normal_probability,
            "normal": normal_probability
        }

    # Two-class softmax output
    elif prediction.shape[-1] == 2:

        probabilities = {
            CLASS_NAMES[0]: float(prediction[0][0]),
            CLASS_NAMES[1]: float(prediction[0][1])
        }

    else:
        raise ValueError(
            "Unexpected model output shape: "
            f"{prediction.shape}"
        )

    predicted_class = max(
        probabilities,
        key=probabilities.get
    )

    confidence = probabilities[predicted_class]

    return predicted_class, confidence, probabilities


# ==========================================
# 6. STREAMLIT USER INTERFACE
# ==========================================

st.title("👁️ Stress Detector")

st.markdown(
    """
    ### Pupil Classification Using CNN

    Upload an eye image to let our trained
    Convolutional Neural Network classify the
    pupil as **Normal** or **Dilated**.
    **Normal** indicates normal condition whereas
    **Dilated** indicates stress condition.
    """
)

st.divider()

# Load model
try:

    with st.spinner("Loading CNN model..."):
        model = load_model()

    st.success("CNN model loaded successfully!")

except Exception as error:

    st.error(
        "Unable to load the CNN model. "
        "Please check your model download URL."
    )

    st.exception(error)
    st.stop()


# ==========================================
# 7. IMAGE UPLOAD
# ==========================================

uploaded_file = st.file_uploader(
    "Upload an eye image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    image = Image.open(uploaded_file)

    st.subheader("Uploaded Image")

    st.image(
        image,
        caption="Your uploaded image",
        width=350
    )

    if st.button("Analyse Image", type="primary"):

        try:

            with st.spinner("Analysing image..."):

                predicted_class, confidence, probabilities = (
                    predict_image(image, model)
                )

            st.divider()

            st.subheader("Prediction Results")

            if predicted_class == "dilated":

                st.warning("Prediction: DILATED")

            else:

                st.success("Prediction: NORMAL")

            st.metric(
                label="Model Confidence",
                value=f"{confidence * 100:.2f}%"
            )

            st.subheader("Class Probabilities")

            st.progress(
                probabilities["dilated"],
                text=(
                    "Dilated: "
                    f"{probabilities['dilated'] * 100:.2f}%"
                )
            )

            st.progress(
                probabilities["normal"],
                text=(
                    "Normal: "
                    f"{probabilities['normal'] * 100:.2f}%"
                )
            )

            st.caption(
                "Confidence represents the model's output, "
                "not the certainty of a medical conclusion."
            )

        except Exception as error:

            st.error("Prediction failed.")
            st.exception(error)


# ==========================================
# 8. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    **About this project**

    This application uses a CNN trained to classify
    pupil images into two categories.

    Pupil appearance can be influenced by lighting,
    camera conditions and other factors.

    This is an experimental image-classification
    project, not a medical or psychological
    diagnostic tool.
    """
)
