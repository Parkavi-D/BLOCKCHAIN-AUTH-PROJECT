import React, { useState } from 'react';
import { View, Text, TouchableOpacity, Image, StyleSheet, Alert, ActivityIndicator } from 'react-native';
import * as ImagePicker from 'expo-image-picker';

export default function AiAuditScreen({ route, navigation }) {
  const { productId } = route.params || { productId: 1 }; // Default for testing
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
      // Replace with your Flask Server URL (use Ngrok or Local IP)
      const response = await fetch(`http://127.0.0.1:5000/verify/${productId}`, {
        method: 'POST',
        body: formData,
        headers: {
          'Content-Type': 'multipart/form-data',
          'X-Requested-With': 'XMLHttpRequest'
        },
      });

      const data = await response.json();
      setLoading(false);
      
      Alert.alert(
        "AI Forensic Result",
        `Status: ${data.status}\nSimilarity Score: ${data.score}%`,
        [{ text: "OK", onPress: () => navigation.navigate('Home') }]
      );
    } catch (error) {
      setLoading(false);
      Alert.alert("Connection Error", "Could not reach the AI verification server.");
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Visual Forensic Audit</Text>
      <Text style={styles.subtitle}>Analyzing logo geometry and font kerning...</Text>
      
      {image && <Image source={{ uri: image }} style={styles.preview} />}
      
      {loading ? (
        <ActivityIndicator size="large" color="#1e3a8a" />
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
  preview: { width: 250, height: 250, borderRadius: 15, marginBottom: 20 },
  button: { backgroundColor: '#1e3a8a', padding: 15, borderRadius: 10, width: '100%', alignItems: 'center' },
  buttonText: { color: '#fff', fontWeight: 'bold', fontSize: 16 }
});