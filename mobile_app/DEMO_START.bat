@echo off
title AUTH-CHAIN FINAL DEMO
color 0B

:: 1. Start Ngrok with your PERMANENT URL
start "NGROK BRIDGE" cmd /k "ngrok http --url=noninterruptive-lily-dawdlingly.ngrok-free.dev 5000"

:: 2. Wait for bridge
timeout /t 3

:: 3. Start Flask Backend
cd /d C:\Users\K7\OneDrive\Documents\project\backend
start "BACKEND SERVER" cmd /k "venv\Scripts\activate && python app.py"

:: 4. Start Mobile App
cd /d C:\Users\K7\OneDrive\Documents\project\mobile_app
start "MOBILE APP" cmd /k "npx expo start"

echo --------------------------------------------------
echo SYSTEM ONLINE: Your permanent QR codes are ready!
echo --------------------------------------------------
pause