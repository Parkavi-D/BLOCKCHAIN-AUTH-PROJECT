// project/mobile_app/screens/HistoryScreen.js
import React, { useState } from 'react';
import { View, Text, StyleSheet, Button, ScrollView, Alert } from 'react-native';

// Example product data structure
const simulatedProduct = {
  id: 101,
  name: "Premium Soap Bar",
  nfc_uid: "04A674B2A10980", // Simulated unique NFC ID
  batch: "BATCH-2024-JAN-001",
  mfg: "2024-01-01",
  exp: "2025-01-01",
  status: "VERIFIED: Genuine Product",
  history: [
    { role: "Retailer", info: "Received by Retailer: City Mart on 2024-02-15", time: "2024-02-15 10:00:00 UTC" },
    { role: "Distributor", info: "Received by Distributor: Global Supply on 2024-02-05. Departed on: 2024-02-10", time: "2024-02-10 16:30:00 UTC" },
    { role: "Supplier", info: "Received by Supplier: Regional Goods on 2024-01-20. Departed on: 2024-02-01", time: "2024-02-01 12:00:00 UTC" },
    { role: "Manufacturer", info: "Product departed from Manufacturer: ChemCo on 2024-01-15", time: "2024-01-15 09:00:00 UTC" },
  ]
};

export default function HistoryScreen({ route, navigation }) {
  const [product, setProduct] = useState(null);
  const [isTapping, setIsTapping] = useState(false);

  const handleNfcTap = () => {
    setIsTapping(true);
    // 1. In a real app, this would trigger the native NFC reader API.
    // 2. The app reads the NFC UID (e.g., '04A674B2A10980').
    // 3. The app sends the UID to the Flask backend's '/api/nfc_verify?uid=...' endpoint.
    // 4. Flask looks up the NFC UID in the blockchain/database and returns product history.

    // --- Simulation ---
    setTimeout(() => {
        setIsTapping(false);
        Alert.alert("NFC Read Successful", `Simulated NFC UID: ${simulatedProduct.nfc_uid}`);
        setProduct(simulatedProduct);
    }, 1500); 
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.tapArea}>
        <Text style={styles.tapText}>Tap NFC Module</Text>
        <Text style={styles.tapSubText}>(Requires NFC-enabled device and an NFC tag to be present in the actual product)</Text>
        <Button 
            title={isTapping ? "Tapping..." : "Simulate NFC Tap"} 
            onPress={handleNfcTap}
            disabled={isTapping}
            color="#1e3a8a"
        />
      </View>

      {product ? (
        <View style={styles.productCard}>
          <Text style={styles.statusText}>{product.status}</Text>
          <Text style={styles.infoText}>**Product Name:** {product.name}</Text>
          <Text style={styles.infoText}>**NFC UID:** {product.nfc_uid}</Text>
          <Text style={styles.infoText}>**Batch ID:** {product.batch}</Text>
          <Text style={styles.infoText}>**MFG/EXP:** {product.mfg} / {product.exp}</Text>
          
          <Text style={styles.historyHeader}>Full Movement History</Text>
          {product.history.map((item, index) => (
            <View key={index} style={styles.historyItem}>
              <Text style={styles.historyRole}>{item.role}</Text>
              <Text style={styles.historyInfo}>{item.info}</Text>
              <Text style={styles.historyTime}>{item.time}</Text>
            </View>
          ))}
        </View>
      ) : (
        <Text style={styles.placeholderText}>Tap the button to simulate NFC reading and verify the product's authenticity.</Text>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f7fa',
    padding: 15,
  },
  tapArea: {
    backgroundColor: '#fff',
    padding: 20,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 20,
    shadowColor: '#000',
    shadowOpacity: 0.1,
    shadowRadius: 5,
    elevation: 2,
  },
  tapText: {
    fontSize: 20,
    fontWeight: '700',
    color: '#1e3a8a',
    marginBottom: 5,
  },
  tapSubText: {
    textAlign: 'center',
    color: '#9ca3af',
    marginBottom: 15,
    fontSize: 12,
  },
  productCard: {
    backgroundColor: '#fff',
    padding: 20,
    borderRadius: 12,
    shadowColor: '#000',
    shadowOpacity: 0.1,
    shadowRadius: 5,
    elevation: 2,
  },
  statusText: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#16a34a',
    marginBottom: 15,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
    paddingBottom: 10,
  },
  infoText: {
    fontSize: 16,
    marginBottom: 8,
    lineHeight: 22,
  },
  historyHeader: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e3a8a',
    marginTop: 20,
    marginBottom: 10,
    borderTopWidth: 1,
    borderTopColor: '#eee',
    paddingTop: 10,
  },
  historyItem: {
    marginBottom: 15,
    paddingLeft: 10,
    borderLeftWidth: 3,
    borderLeftColor: '#3b82f6',
  },
  historyRole: {
    fontSize: 14,
    fontWeight: '600',
    color: '#3b82f6',
  },
  historyInfo: {
    fontSize: 14,
    color: '#4b5563',
  },
  historyTime: {
    fontSize: 12,
    color: '#9ca3af',
  },
  placeholderText: {
    textAlign: 'center',
    color: '#6b7280',
    marginTop: 30,
    fontSize: 16,
  }
});sc