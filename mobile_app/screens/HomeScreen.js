// project/mobile_app/screens/HomeScreen.js
import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { MaterialIcons } from '@expo/vector-icons';

export default function HomeScreen({ navigation }) {
  return (
    <View style={styles.container}>
      <Text style={styles.header}>Customer Verification</Text>
      
      <TouchableOpacity 
        style={styles.card}
        onPress={() => navigation.navigate('ScanQR')}
      >
        <MaterialIcons name="qr-code-scanner" size={40} color="#3b82f6" />
        <Text style={styles.cardTitle}>Scan QR</Text>
        <Text style={styles.cardDescription}>Verify product history using the printed QR code.</Text>
      </TouchableOpacity>

      <TouchableOpacity 
        style={styles.card}
        onPress={() => navigation.navigate('VerifyNFC')}
      >
        <MaterialIcons name="nfc" size={40} color="#10b981" />
        <Text style={styles.cardTitle}>Tap NFC (Simulated)</Text>
        <Text style={styles.cardDescription}>Identify product using unique NFC tag ID.</Text>
      </TouchableOpacity>

      <Text style={styles.footer}>Ensuring genuine products on the blockchain.</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 20,
    backgroundColor: '#f5f7fa',
  },
  header: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e3a8a',
    marginBottom: 30,
    textAlign: 'center',
  },
  card: {
    backgroundColor: '#fff',
    padding: 20,
    borderRadius: 12,
    marginBottom: 20,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 6,
    elevation: 3,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginTop: 10,
    color: '#1e3a8a',
  },
  cardDescription: {
    textAlign: 'center',
    marginTop: 5,
    color: '#4b5563',
  },
  footer: {
    marginTop: 'auto',
    textAlign: 'center',
    color: '#9ca3af',
  }
});