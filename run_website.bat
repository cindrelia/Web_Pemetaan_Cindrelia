@echo off
chcp 65001 >nul
echo ========================================
echo 🚀 MENJALANKAN WEBSITE CLUSTERING
echo ========================================
echo.

echo 📋 Memeriksa virtual environment...
if not exist venv (
    echo ❌ Virtual environment tidak ditemukan!
    echo.
    echo 📥 Silakan jalankan install_windows.bat terlebih dahulu
    echo.
    pause
    exit /b 1
)

echo ✅ Virtual environment ditemukan
echo.

echo 🔄 Mengaktifkan virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ❌ Gagal mengaktifkan virtual environment
    pause
    exit /b 1
)

echo ✅ Virtual environment berhasil diaktifkan
echo.

echo 🧪 Test packages...
python -c "import streamlit, pandas, folium; print('✅ Packages OK')" >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Packages tidak lengkap
    echo.
    echo 📥 Silakan jalankan install_windows.bat terlebih dahulu
    pause
    exit /b 1
)

echo ✅ Semua packages siap
echo.

echo 🌐 Menjalankan website...
echo.
echo 📍 Website akan terbuka di browser
echo 🌐 URL: http://localhost:8501
echo.
echo ⚠️  Tekan Ctrl+C untuk menghentikan website
echo.

streamlit run main_app.py

echo.
echo 👋 Website telah dihentikan
pause
