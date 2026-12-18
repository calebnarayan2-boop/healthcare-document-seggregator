
import tensorflow as tf
import numpy as np
from pathlib import Path
from tensorflow.keras.utils import load_img, img_to_array

MODEL_PATH = (
    Path(__file__).resolve().parent.parent
    / "cnn_project"
    / "medical_modality_cnn.keras"
)

model = tf.keras.models.load_model(MODEL_PATH)

class_names = ["CT", "MRI", "US", "XRAY"]

def classify_modality(image_path):

    image = load_img(image_path, target_size=(128, 128))
    image = img_to_array(image)
    image = np.expand_dims(image, axis=0)

    prediction = model.predict(image, verbose=0)

    index = np.argmax(prediction)

    return {
        "modality": class_names[index],
        "confidence": round(float(prediction[0][index]) * 100, 2)
    }
