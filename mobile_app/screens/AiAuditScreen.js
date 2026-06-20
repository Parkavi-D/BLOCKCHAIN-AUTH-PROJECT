import React, { useState } from 'react';
import { View, Text, TouchableOpacity, Image, StyleSheet, Alert, ActivityIndicator } from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import { BASE_URL } from '../config'; 

export default function AiAuditScreen({ route, navigation }) {
  const productId = route.params?.productId || 1; 
  const [image, setImage] = useState(null);
  const [loading, setLoading] = useState(false);

  const captureImage = async () => {
    const permissionResult = await ImagePicker.requestCameraPermissionsAsync();
    if (permissionResult.granted === false) {
      Alert.alert("Permission Required", "Camera access is needed for visual audit.");
      return;
    }

    const result = await ImagePicker.launchCameraAsync({
      allowsEditing: true,
      aspect: [1, 1],
      quality: 0.8,
    });

    if (!result.canceled) {
      setImage(result.assets[0].uri);
      performAiAudit(result.assets[0].uri);
    }
  };

  const performAiAudit = async (uri) => {
    setLoading(true);
    let formData = new FormData();
    formData.append('live_photo', {
      uri: uri,
      name: `audit_${productId}.jpg`,
      type: 'image/jpeg',
    });

    try {
      /**
       * CRITICAL UPDATE: 
       * 1. Added '?format=json' to ensure the server sends JSON data, not an HTML page.
       * 2. This prevents the "Unexpected character: <" SyntaxError.
       */
      const response = await fetch(`${BASE_URL}/verify/${productId}?format=json`, {
        method: 'POST',
        body: formData,
        headers: {
          'Content-Type': 'multipart/form-data',
          'X-Requested-With': 'XMLHttpRequest'
        },
      });

      const data = await response.json();
      setLoading(false);
      
      /**
       * EUCLIDEAN DISTANCE LOGIC:
       * We capture the 'euclidean_distance' variable from the backend.
       * If it's missing, we fall back to 'score' for compatibility.
       */
      const finalMetric = data.euclidean_distance !== undefined 
        ? data.euclidean_distance 
        : (data.score || 0);

      // DECISION FUSION: Pass the Forensic Distance and Blockchain Status to the next screen
      navigation.navigate('VerifyNFC', { 
        productId: productId,
        aiStatus: data.status,
        aiScore: finalMetric, // This represents the Euclidean Distance (d)
        history: data.movements // Passing supply chain history to the result screen
      });

    } catch (error) {
      setLoading(false);
      console.error("Audit Error:", error);
      Alert.alert(
        "Audit Failed", 
        "The AI forensic server returned an invalid response. Ensure your Flask server is running and your IP address is correct."
      );
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Visual Forensic Audit</Text>
      <Text style={styles.subtitle}>
        Analyzing Product ID: {productId}
      </Text>
      
      {image && <Image source={{ uri: image }} style={styles.preview} />}
      
      {loading ? (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#1e3a8a" />
          <Text style={styles.loadingText}>Analyzing Packaging Geometry...</Text>
          <Text style={styles.loadingSubText}>Computing Euclidean Distance (d)</Text>
        </View>
      ) : (
        <TouchableOpacity style={styles.button} onPress={captureImage}>
          <Text style={styles.buttonText}>Capture Packaging Photo</Text>
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: 20, backgroundColor: '#f8fafc' },
  title: { fontSize: 22, fontWeight: 'bold', color: '#1e3a8a' },
  subtitle: { fontSize: 14, color: '#64748b', marginBottom: 20 },
  preview: { width: 250, height: 250, borderRadius: 15, marginBottom: 20, borderWidth: 1, borderColor: '#cbd5e1' },
  button: { backgroundColor: '#1e3a8a', padding: 15, borderRadius: 10, width: '100%', alignItems: 'center' },
  buttonText: { color: '#fff', fontWeight: 'bold', fontSize: 16 },
  loadingContainer: { alignItems: 'center' },
  loadingText: { marginTop: 10, color: '#1e3a8a', fontWeight: '600' },
  loadingSubText: { fontSize: 12, color: '#64748b', marginTop: 4 }
});