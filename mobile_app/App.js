// project/mobile_app/App.js
import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import HomeScreen from './screens/HomeScreen';
import ScanScreen from './screens/ScanScreen';
import HistoryScreen from './screens/HistoryScreen';
import AiAuditScreen from './screens/AiAuditScreen'; // New AI Screen
export const BASE_URL = "https://noninterruptive-lily-dawdlingly.ngrok-free.dev";

const Stack = createStackNavigator();

export default function App() {
  return (
    <NavigationContainer>
      <Stack.Navigator 
        initialRouteName="Home"
        screenOptions={{
          headerStyle: {
            backgroundColor: '#1e3a8a',
          },
          headerTintColor: '#fff',
          headerTitleStyle: {
            fontWeight: 'bold',
          },
        }}
      >
        <Stack.Screen 
          name="Home" 
          component={HomeScreen} 
          options={{ title: 'Product Authenticator' }} 
        />
        <Stack.Screen 
          name="ScanQR" 
          component={ScanScreen} 
          options={{ title: 'Scan Product QR' }} 
        />
        <Stack.Screen 
          name="VerifyNFC" 
          component={HistoryScreen} 
          options={{ title: 'Tap NFC (Simulated)' }} 
        />
        {/* NEW: AI/ML Visual Forensic Audit Screen */}
        <Stack.Screen 
          name="AiAudit" 
          component={AiAuditScreen} 
          options={{ title: 'AI Visual Audit' }} 
        />
      </Stack.Navigator>
    </NavigationContainer>
  );
}