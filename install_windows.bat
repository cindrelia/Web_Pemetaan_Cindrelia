@echo off
chcp 65001 >nul
echo ========================================
echo 🚀 INSTALASI WEBSITE CLUSTERING
echo ========================================
echo.

echo 📋 Memeriksa Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python tidak ditemukan!
    echo.
    echo 📥 Silakan download dan install Python dari:
    echo    https://python.org/downloads
    echo.
    echo ⚠️  Pastikan centang "Add Python to PATH" saat instalasi
    echo.
    pause
    exit /b 1
)

echo ✅ Python ditemukan:
python --version
echo.

echo 📦 Membuat virtual environment...
if exist venv (
    echo ⚠️  Virtual environment sudah ada, menghapus yang lama...
    rmdir /s /q venv
)

python -m venv venv
if %errorlevel% neq 0 (
    echo ❌ Gagal membuat virtual environment
    pause
    exit /b 1
)

echo ✅ Virtual environment berhasil dibuat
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

echo 📥 Update pip...
python -m pip install --upgrade pip
echo.

echo 📦 Install dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ Gagal install dependencies
    echo.
    echo 🔧 Coba install manual:
    echo    pip install streamlit pandas folium streamlit-folium scikit-learn plotly openpyxl
    pause
    exit /b 1
)

echo ✅ Semua dependencies berhasil diinstall
echo.

echo 🧪 Test import packages...
python -c "import streamlit, pandas, folium; print('✅ Semua packages berhasil diimport!')"
if %errorlevel% neq 0 (
    echo ❌ Gagal import packages
    pause
    exit /b 1
)

echo.
echo ========================================
echo 🎉 INSTALASI BERHASIL!
echo ========================================
echo.
echo 🚀 Untuk menjalankan website:
echo    1. Buka Command Prompt di folder ini
echo    2. Ketik: venv\Scripts\activate
echo    3. Ketik: streamlit run main_app.py
echo.
echo 🌐 Website akan terbuka di: http://localhost:8501
echo.
pause
