import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, ActivityIndicator, Alert } from 'react-native';
import { BASE_URL } from '../config'; // Use config.js for the URL

export default function HistoryScreen({ route, navigation }) {
  // Extract data passed from the QR/AI scan
  const { productId, aiStatus, aiScore } = route.params || { productId: 1 };
  
  const [product, setProduct] = useState(null);
  const [movements, setMovements] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchFullAuditData();
  }, [productId]);

  const fetchFullAuditData = async () => {
    setLoading(true);
    try {
      // 1. Fetch Product & Supply Chain History from Blockchain via Flask
      const response = await fetch(`${BASE_URL}/verify/${productId}`, {
          headers: { 'X-Requested-With': 'XMLHttpRequest' }
      });
      
      if (!response.ok) throw new Error("Server Unreachable");

      const data = await response.json();
      
      setProduct(data.product);
      setMovements(data.movements || []);
    } catch (error) {
      console.error(error);
      Alert.alert("Blockchain Error", "Could not fetch ledger data.");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <View style={[styles.container, {justifyContent: 'center'}]}>
        <ActivityIndicator size="large" color="#1e3a8a" />
        <Text style={{textAlign: 'center', marginTop: 10}}>Consolidating Ledger Data...</Text>
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      
      {/* SECTION 1: AI VISUAL AUDIT RESULTS (FORENSIC LAYER) */}
      <View style={[styles.productCard, { borderTopWidth: 5, borderTopColor: aiScore > 80 ? '#10b981' : '#ef4444' }]}>
        <Text style={styles.historyHeader}>Visual Forensic Result</Text>
        <Text style={[styles.statusText, { color: aiScore > 80 ? '#16a34a' : '#dc2626' }]}>
          {aiStatus || "No AI Audit Performed"}
        </Text>
        <Text style={styles.infoText}>
          <Text style={styles.bold}>Confidence Score:</Text> {aiScore ? `${aiScore}%` : "N/A"}
        </Text>
      </View>

      {/* SECTION 2: BLOCKCHAIN IDENTITY (DIGITAL LAYER) */}
      {product && (
        <View style={styles.productCard}>
          <Text style={styles.historyHeader}>Digital Identity</Text>
          <Text style={styles.infoText}><Text style={styles.bold}>Product Name:</Text> {product.name}</Text>
          <Text style={styles.infoText}><Text style={styles.bold}>Batch ID:</Text> {product.batch_label}</Text>
          <Text style={styles.infoText}><Text style={styles.bold}>NFC UID:</Text> {product.nfc || "Simulated Hardware ID"}</Text>
          <Text style={styles.infoText}><Text style={styles.bold}>MFG Date:</Text> {product.mfg}</Text>
        </View>
      )}

      {/* SECTION 3: SUPPLY CHAIN TIMELINE (TRACEABILITY LAYER) */}
      <View style={styles.productCard}>
        <Text style={styles.historyHeader}>Supply Chain Movement History</Text>
        {movements.length > 0 ? (
          movements.map((item, index) => (
            <View key={index} style={styles.historyItem}>
              <Text style={styles.historyRole}>{item.role}</Text>
              <Text style={styles.historyInfo}>{item.info}</Text>
              <Text style={styles.historyTime}>{item.time}</Text>
              <Text style={styles.historyAddress}>Tx Node: {item.address.substring(0, 15)}...</Text>
            </View>
          ))
        ) : (
          <Text style={styles.placeholderText}>Initial Manufacturer entry recorded.</Text>
        )}
      </View>

      <View style={{height: 40}} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f5f7fa', padding: 15 },
  productCard: { backgroundColor: '#fff', padding: 20, borderRadius: 12, elevation: 3, marginBottom: 15 },
  statusText: { fontSize: 20, fontWeight: 'bold', marginVertical: 10 },
  infoText: { fontSize: 15, marginBottom: 6, color: '#4b5563' },
  bold: { fontWeight: 'bold', color: '#1e3a8a' },
  historyHeader: { fontSize: 16, fontWeight: '800', color: '#1e3a8a', textTransform: 'uppercase', letterSpacing: 1, borderBottomWidth: 1, borderBottomColor: '#eee', paddingBottom: 5, marginBottom: 10 },
  historyItem: { marginBottom: 15, paddingLeft: 12, borderLeftWidth: 3, borderLeftColor: '#3b82f6' },
  historyRole: { fontSize: 14, fontWeight: '700', color: '#3b82f6' },
  historyInfo: { fontSize: 13, color: '#4b5563', marginVertical: 2 },
  historyTime: { fontSize: 11, color: '#9ca3af' },
  historyAddress: { fontSize: 10, color: '#cbd5e1', fontStyle: 'italic' },
  placeholderText: { textAlign: 'center', color: '#6b7280', marginTop: 10 }
});