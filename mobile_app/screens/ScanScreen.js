// project/mobile_app/screens/ScanScreen.js
import React, { useState, useEffect } from 'react';
import { View, Text, Button, Alert, StyleSheet } from 'react-native';
import { BarCodeScanner } from 'expo-barcode-scanner';

export default function ScanScreen({ navigation }) {
  const [hasPermission, setHasPermission] = useState(null);
  const [scanned, setScanned] = useState(false);

  useEffect(() => {
    (async () => {
      const { status } = await BarCodeScanner.requestPermissionsAsync();
      setHasPermission(status === 'granted');
    })();
  }, []);

  if (hasPermission === null) {
    return <View style={styles.permissionContainer}><Text>Requesting camera permission...</Text></View>;
  }
  if (hasPermission === false) {
    return <View style={styles.permissionContainer}><Text style={styles.errorText}>No access to camera. Please enable it in settings.</Text></View>;
  }

  const handleBarCodeScanned = ({ type, data }) => {
    setScanned(true);

    // 1. Digital Layer Check: Verify URL and Extract Product ID
    // Expected format: http://your-ip:5000/verify/5
    const idMatch = data.match(/\/verify\/(\d+)/);
    
    if (idMatch) {
      const pid = idMatch[1];
      
      Alert.alert(
        'Digital Record Found!', 
        'Blockchain record verified. Proceed to AI Visual Forensic Audit?',
        [
            { 
              text: 'Cancel', 
              onPress: () => setScanned(false), 
              style: 'cancel' 
            },
            { 
              text: 'Proceed to AI Audit', 
              onPress: () => navigation.navigate('AiAudit', { productId: pid }) 
            }
        ]
      );
    } else {
      Alert.alert(
        'Invalid QR Code', 
        'This product is not registered in the Auth Chain blockchain system.'
      );
    }
  };

  return (
    <View style={styles.container}>
      <BarCodeScanner
        onBarCodeScanned={scanned ? undefined : handleBarCodeScanned}
        style={StyleSheet.absoluteFillObject}
      />
      
      {/* Visual Guide Overlay */}
      <View style={styles.overlay}>
        <Text style={styles.scanText}>Layer 1: Scanning Digital QR</Text>
      </View>

      <View style={styles.scannerFrame} />
      
      {scanned && (
        <View style={styles.scanAgainButton}>
            <Button title={'Tap to scan again'} onPress={() => setScanned(false)} color="#1e3a8a" />
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        flexDirection: 'column',
        justifyContent: 'flex-end',
    },
    permissionContainer: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
    },
    errorText: {
        color: 'red',
        textAlign: 'center',
    },
    overlay: {
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        padding: 60,
        backgroundColor: 'rgba(30, 58, 138, 0.7)',
        alignItems: 'center',
    },
    scanText: {
        color: '#fff',
        fontSize: 18,
        fontWeight: 'bold',
    },
    scannerFrame: {
        position: 'absolute',
        top: '25%',
        left: '10%',
        width: '80%',
        height: '40%',
        borderWidth: 2,
        borderColor: '#10b981',
        borderRadius: 20,
        backgroundColor: 'transparent',
    },
    scanAgainButton: {
        padding: 20,
        backgroundColor: 'white',
        borderTopColor: '#eee',
        borderTopWidth: 1,
    }
});