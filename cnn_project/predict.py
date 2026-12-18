
import tensorflow as tf
import numpy as np
from tensorflow.keras.utils import load_img, img_to_array

model = tf.keras.models.load_model("medical_modality_cnn.keras")

class_names = ["CT", "MRI", "US", "XRAY"]

image_path = input("Enter image path: ")

image = load_img(image_path, target_size=(128, 128))
image = img_to_array(image)
image = np.expand_dims(image, axis=0)

prediction = model.predict(image)

predicted_class = class_names[np.argmax(prediction)]
confidence = np.max(prediction) * 100

print("Prediction:", predicted_class)
print("Confidence:", round(float(confidence), 2), "%")
