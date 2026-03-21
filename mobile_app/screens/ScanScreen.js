import React, { useState, useEffect } from 'react';
import { View, Text, Alert, StyleSheet } from 'react-native';
import { BarCodeScanner } from 'expo-barcode-scanner';
import NfcManager, { NfcTech } from 'react-native-nfc-manager';

export default function ScanScreen({ navigation }) {
  const [hasPermission, setHasPermission] = useState(null);
  const [scanned, setScanned] = useState(false);

  useEffect(() => {
    // FIX FOR LOG 4: Safely start NFC and Camera
    const initializeHardware = async () => {
      try {
        await NfcManager.start();
      } catch (e) {
        console.warn("NFC not supported or disabled on this device.");
      }

      const { status } = await BarCodeScanner.requestPermissionsAsync();
      setHasPermission(status === 'granted');
    };

    initializeHardware();

    // Cleanup NFC on unmount
    return () => {
      NfcManager.setEventListener(NfcTech.Ndef, null);
      NfcManager.unregisterTagEvent().catch(() => null);
    };
  }, []);

  const handleBarCodeScanned = ({ data }) => {
    setScanned(true);
    // Matches your Flask URL structure: /verify/ID
    const idMatch = data.match(/\/verify\/(\d+)/);
    
    if (idMatch) {
      const pid = idMatch[1];
      
      Alert.alert(
        'Step 1: QR Verified', 
        'Choose the next verification layer:',
        [
          { 
            text: 'AI Audit (Packaging)', 
            onPress: () => navigation.navigate('AiAudit', { productId: pid }) 
          },
          { 
            text: 'NFC Scan (Hardware)', 
            onPress: () => triggerNfcHardwareCheck(pid) 
          },
          { 
            text: 'Cancel', 
            onPress: () => setScanned(false), 
            style: 'cancel' 
          },
        ]
      );
    } else {
      Alert.alert('Error', 'Invalid QR code detected.');
      setScanned(false);
    }
  };

  const triggerNfcHardwareCheck = async (pid) => {
    try {
      const isSupported = await NfcManager.isSupported();
      if (!isSupported) {
        Alert.alert("Hardware Error", "This phone does not support NFC.");
        setScanned(false);
        return;
      }

      Alert.alert("NFC Active", "Please tap the product tag now.");
      await NfcManager.requestTechnology(NfcTech.Ndef);
      const tag = await NfcManager.getTag();
      
      if (tag && tag.id) {
          Alert.alert("Layer 2 Success", `Hardware ID: ${tag.id} verified.`);
          navigation.navigate('AiAudit', { productId: pid, nfcUid: tag.id });
      }
    } catch (ex) {
      Alert.alert("NFC Error", "Tag not detected. Proceeding to AI Audit.");
      navigation.navigate('AiAudit', { productId: pid });
    } finally {
      NfcManager.cancelTechnologyRequest().catch(() => null);
      setScanned(false);
    }
  };

  if (hasPermission === null) return <View style={styles.container}><Text>Requesting Camera Access...</Text></View>;
  if (hasPermission === false) return <View style={styles.container}><Text>No Camera Access</Text></View>;

  return (
    <View style={styles.container}>
      <BarCodeScanner
        onBarCodeScanned={scanned ? undefined : handleBarCodeScanned}
        style={StyleSheet.absoluteFillObject}
      />
      <View style={styles.overlay}>
        <Text style={styles.scanText}>MULTI-LAYERED SCANNING ACTIVE</Text>
      </View>
      <View style={styles.scannerFrame} />
    </View>
  );
}

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: '#000', justifyContent: 'center', alignItems: 'center' },
    overlay: { position: 'absolute', top: 0, left: 0, right: 0, padding: 60, backgroundColor: 'rgba(30, 58, 138, 0.8)', alignItems: 'center' },
    scanText: { color: '#fff', fontSize: 16, fontWeight: 'bold' },
    scannerFrame: { position: 'absolute', top: '25%', left: '10%', width: '80%', height: '40%', borderWidth: 2, borderColor: '#3b82f6', borderRadius: 20 }
});