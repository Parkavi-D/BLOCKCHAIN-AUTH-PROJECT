import tensorflow as tf
from tensorflow.keras.preprocessing import image
import numpy as np
from scipy.spatial.distance import cosine

# Load a pre-trained feature extractor (e.g., MobileNetV2)
# This model converts images into "Visual Fingerprints"
model = tf.keras.applications.MobileNetV2(weights='imagenet', include_top=False, pooling='avg')

def get_embedding(img_path):
    img = image.load_img(img_path, target_size=(224, 224))
    x = image.img_to_array(img)
    x = np.expand_dims(x, axis=0)
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
    return model.predict(x)

def verify_visuals(master_path, live_path):
    """Calculates Cosine Similarity between two images"""
    feat1 = get_embedding(master_path).flatten()
    feat2 = get_embedding(live_path).flatten()
    
    # Cosine Similarity: 1.0 is a perfect match
    similarity = 1 - cosine(feat1, feat2)
    return similarity