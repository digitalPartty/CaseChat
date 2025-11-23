@echo off
echo ========================================
echo Installing Gemini Context Caching
echo ========================================
echo.

cd backend

echo Installing Python dependencies...
pip install google-generativeai==0.3.2
echo.

echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Add your GOOGLE_API_KEY to backend/.env
echo 2. Set USE_CONTEXT_CACHING=true in backend/.env
echo 3. Restart the backend server
echo.
echo See docs/GEMINI_CACHING_SETUP.md for details
echo.
pause
