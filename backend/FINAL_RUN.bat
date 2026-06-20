@echo off
title AUTH-CHAIN ULTIMATE STARTUP
color 0B

:: 1. DEPLOY BLOCKCHAIN 
echo [1/4] Starting Blockchain Layer...
cd /d "C:\Users\K7\Downloads\blockchain-project\backend\blockchain"
:: Removed --reset so your registered products stay saved
call truffle migrate

:: 2. AUTO-UPDATE JSON ADDRESS
echo [2/4] Syncing Contract Address...
ping 127.0.0.1 -n 4 > nul
powershell -Command "$addr = (Get-Content build/contracts/ProductAuth.json | ConvertFrom-Json).networks.'5777'.address; $json = Get-Content contract_info.json | ConvertFrom-Json; $json.address = $addr; $json | ConvertTo-Json -Compress | Out-File -FilePath contract_info.json -Encoding ascii"
echo Address updated!

:: 3. START NGROK & BACKEND
echo [3/4] Waiting for files to sync...
ping 127.0.0.1 -n 6 > nul
echo Starting Server Tier...
:: Using your specific domain
start "NGROK" cmd /k "ngrok http --domain=noninterruptive-lily-dawdlingly.ngrok-free.dev 5000"
cd /d "C:\Users\K7\Downloads\blockchain-project\backend"
start "BACKEND" cmd /k "venv\Scripts\activate && python app.py"

:: 4. MOBILE TIER (UPDATED FOR STABILITY)
echo [4/4] Starting Mobile Tier...
ping 127.0.0.1 -n 8 > nul
cd /d "C:\Users\K7\Downloads\blockchain-project\mobile_app"

:: We use --lan because it generates the QR code faster and more reliably.
:: '-c' clears the cache to prevent old IP address errors.
start "MOBILE APP" cmd /k "npx expo start --lan -c"

echo --------------------------------------------------
echo PROJECT READY: Check the open terminal windows.
echo --------------------------------------------------
echo IMPORTANT: If you scanned the QR with Expo Go, 
echo ensure your phone is on the same Ngrok URL!
echo --------------------------------------------------
pause