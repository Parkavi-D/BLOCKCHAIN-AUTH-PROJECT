import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { MaterialIcons, MaterialCommunityIcons } from '@expo/vector-icons';

export default function HomeScreen({ navigation }) {
  return (
    <View style={styles.container}>
      <Text style={styles.header}>Product Verification</Text>
      
      {/* 1. Standard QR Scan (Start of Ledger Verification) */}
      <TouchableOpacity 
        style={styles.card}
        onPress={() => navigation.navigate('ScanQR')}
      >
        <MaterialIcons name="qr-code-scanner" size={40} color="#3b82f6" />
        <Text style={styles.cardTitle}>Scan QR Code</Text>
        <Text style={styles.cardDescription}>Verify history and choose further audit layers.</Text>
      </TouchableOpacity>

      {/* 2. Direct AI Audit (For Packaging Verification Only) */}
      <TouchableOpacity 
        style={[styles.card, { borderColor: '#8b5cf6', borderWidth: 1 }]}
        onPress={() => navigation.navigate('AiAudit')}
      >
        <MaterialCommunityIcons name="auto-fix" size={40} color="#8b5cf6" />
        <Text style={styles.cardTitle}>AI Visual Audit</Text>
        <Text style={styles.cardDescription}>Forensic packaging check (Direct access).</Text>
      </TouchableOpacity>

      {/* 3. NFC Simulation (Optional Layer) */}
      <TouchableOpacity 
        style={styles.card}
        onPress={() => navigation.navigate('VerifyNFC')}
      >
        <MaterialIcons name="nfc" size={40} color="#10b981" />
        <Text style={styles.cardTitle}>Tap NFC (Simulated)</Text>
        <Text style={styles.cardDescription}>Hardware-level chip validation.</Text>
      </TouchableOpacity>

      <Text style={styles.footer}>Multi-Layered Blockchain Security</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#f5f7fa' },
  header: { fontSize: 24, fontWeight: 'bold', color: '#1e3a8a', marginBottom: 30, textAlign: 'center' },
  card: { backgroundColor: '#fff', padding: 20, borderRadius: 12, marginBottom: 20, alignItems: 'center', elevation: 3 },
  cardTitle: { fontSize: 18, fontWeight: '600', marginTop: 10, color: '#1e3a8a' },
  cardDescription: { textAlign: 'center', marginTop: 5, color: '#4b5563' },
  footer: { marginTop: 'auto', textAlign: 'center', color: '#9ca3af' }
});