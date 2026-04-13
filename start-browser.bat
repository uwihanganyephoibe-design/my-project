@echo off
title AI ChatBot - Browser Server
color 0A

echo ========================================
echo    AI ChatBot - Browser Server
echo ========================================
echo.

echo 🚀 Starting AI ChatBot in your browser...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python first.
    echo 📥 Download from: https://python.org
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Check if required files exist
if not exist "simple-server.py" (
    echo ❌ simple-server.py not found!
    pause
    exit /b 1
)

if not exist "browser-api.html" (
    echo ❌ browser-api.html not found!
    pause
    exit /b 1
)

echo ✅ Required files found
echo.

REM Check if Ollama is running
echo 🔍 Checking if Ollama is running...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Ollama might not be running!
    echo 💡 Start Ollama first, or the chatbot might not work properly
    echo.
)

echo 🌐 Starting browser server...
echo 📝 The chat will open in your default browser
echo 🛑 Press Ctrl+C to stop the server
echo.
echo ========================================

REM Start the Python server
python simple-server.py

echo.
echo 👋 Server stopped
pause
