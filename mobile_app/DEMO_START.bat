@echo off
title AUTH-CHAIN FINAL DEMO
color 0B

:: 1. Start Ngrok Tunnel (For Backend access via Internet)
start "NGROK TUNNEL" cmd /k "ngrok http --domain=noninterruptive-lily-dawdlingly.ngrok-free.dev 5000"

:: Wait 3 seconds
timeout /t 3 /nobreak > nul

:: 2. Start Flask Backend
cd /d "C:\Users\K7\Downloads\blockchain-project\backend"
start "BACKEND SERVER" cmd /k "venv\Scripts\activate && python app.py"

:: 3. Physical Bridge (Using the files you just pasted)
echo Connecting to Android device via USB...
cd /d "C:\Users\K7\Downloads\blockchain-project\mobile_app"
.\adb reverse tcp:8081 tcp:8081
.\adb reverse tcp:5000 tcp:5000

:: 4. Start Mobile App in Offline Mode to bypass the bodyStream error
set EXPO_OFFLINE=1
cd /d "C:\Users\K7\Downloads\blockchain-project\mobile_app"
start "MOBILE APP" cmd /k "npx expo start --localhost"

echo --------------------------------------------------
echo SYSTEM ONLINE: Port Forwarding Active.
echo 1. Connect phone via USB.
echo 2. Enable USB Debugging in Developer Options.
echo --------------------------------------------------
pause