import tensorflow as tf
from tensorflow.keras.preprocessing import image
import numpy as np
from scipy.spatial.distance import euclidean

# MobileNetV2 extracts deep visual features (1280-dimensional vectors)
# We use pooling='avg' to get a global feature vector
model = tf.keras.applications.MobileNetV2(weights='imagenet', include_top=False, pooling='avg')

def get_embedding(img_path):
    img = image.load_img(img_path, target_size=(224, 224))
    x = image.img_to_array(img)
    x = np.expand_dims(x, axis=0)
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
    embedding = model.predict(x, verbose=0).flatten()
    
    # NEW: Normalize the vector (This is the secret to accuracy!)
    norm_embedding = embedding / np.linalg.norm(embedding)
    return norm_embedding

def verify_visuals_oneshot(master_path, live_path):
    """
    Calculates Euclidean Distance (d).
    Logic: Smaller 'd' means higher similarity.
    """
    try:
        # Extract embeddings for both images
        feat_master = get_embedding(master_path)
        feat_live = get_embedding(live_path)
        
        # Calculate raw Euclidean Distance
        d = euclidean(feat_master, feat_live)
        
        # Print to terminal so you can see the number during testing
        print(f"--- Forensic Audit Result: Distance d = {d:.4f} ---")
        
        return float(d)
    except Exception as e:
        print(f"One-Shot Forensic Error: {e}")
        return 99.0