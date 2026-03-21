# project/backend/aiml_verify.py
import tensorflow as tf
from tensorflow.keras.preprocessing import image
import numpy as np
from scipy.spatial.distance import cosine

# Shared weights backbone for Siamese Architecture
model = tf.keras.applications.MobileNetV2(weights='imagenet', include_top=False, pooling='avg')

def get_embedding(img_path):
    """Generates a Visual Fingerprint (embedding) for a product image."""
    img = image.load_img(img_path, target_size=(224, 224))
    x = image.img_to_array(img)
    x = np.expand_dims(x, axis=0)
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
    return model.predict(x)

def verify_visuals_oneshot(master_path, live_path):
    """
    Calculates Cosine Similarity for One-Shot Verification.
    1.0 = Perfect Identity Match.
    """
    try:
        # Generate embeddings for the Master Template and the Live Scan
        feat_master = get_embedding(master_path).flatten()
        feat_live = get_embedding(live_path).flatten()
        
        # Calculate similarity (1 minus distance)
        similarity = 1 - cosine(feat_master, feat_live)
        return float(similarity)
    except Exception as e:
        print(f"One-Shot Error: {e}")
        return 0.0