#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================"
echo -e "🚀 INSTALASI WEBSITE CLUSTERING"
echo -e "========================================${NC}"
echo

# Check if Python is installed
echo -e "${BLUE}📋 Memeriksa Python...${NC}"
if command -v python3 &> /dev/null; then
    echo -e "${GREEN}✅ Python3 ditemukan:${NC}"
    python3 --version
elif command -v python &> /dev/null; then
    echo -e "${GREEN}✅ Python ditemukan:${NC}"
    python --version
else
    echo -e "${RED}❌ Python tidak ditemukan!${NC}"
    echo
    echo -e "${YELLOW}📥 Silakan install Python:${NC}"
    echo -e "   Ubuntu/Debian: sudo apt install python3 python3-pip python3-venv"
    echo -e "   macOS: brew install python"
    echo -e "   Atau download dari: https://python.org/downloads"
    echo
    exit 1
fi

# Determine Python command
PYTHON_CMD=""
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
fi

echo

# Check if pip is installed
echo -e "${BLUE}📦 Memeriksa pip...${NC}"
if ! command -v pip3 &> /dev/null && ! command -v pip &> /dev/null; then
    echo -e "${YELLOW}⚠️  pip tidak ditemukan, mencoba install...${NC}"
    if command -v apt &> /dev/null; then
        sudo apt update && sudo apt install -y python3-pip
    elif command -v brew &> /dev/null; then
        brew install python
    fi
fi

echo

# Create virtual environment
echo -e "${BLUE}📦 Membuat virtual environment...${NC}"
if [ -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment sudah ada, menghapus yang lama...${NC}"
    rm -rf venv
fi

$PYTHON_CMD -m venv venv
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Gagal membuat virtual environment${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Virtual environment berhasil dibuat${NC}"
echo

# Activate virtual environment
echo -e "${BLUE}🔄 Mengaktifkan virtual environment...${NC}"
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Gagal mengaktifkan virtual environment${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Virtual environment berhasil diaktifkan${NC}"
echo

# Update pip
echo -e "${BLUE}📥 Update pip...${NC}"
python -m pip install --upgrade pip
echo

# Install dependencies
echo -e "${BLUE}📦 Install dependencies...${NC}"
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
else
    echo -e "${YELLOW}⚠️  requirements.txt tidak ditemukan, install manual...${NC}"
    pip install streamlit pandas folium streamlit-folium scikit-learn plotly openpyxl numpy
fi

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Gagal install dependencies${NC}"
    echo
    echo -e "${YELLOW}🔧 Coba install manual:${NC}"
    echo -e "   pip install streamlit pandas folium streamlit-folium scikit-learn plotly openpyxl"
    exit 1
fi

echo -e "${GREEN}✅ Semua dependencies berhasil diinstall${NC}"
echo

# Test import packages
echo -e "${BLUE}🧪 Test import packages...${NC}"
python -c "import streamlit, pandas, folium; print('✅ Semua packages berhasil diimport!')"
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Gagal import packages${NC}"
    exit 1
fi

echo
echo -e "${GREEN}========================================"
echo -e "🎉 INSTALASI BERHASIL!"
echo -e "========================================${NC}"
echo
echo -e "${BLUE}🚀 Untuk menjalankan website:${NC}"
echo -e "   1. Buka terminal di folder ini"
echo -e "   2. Ketik: source venv/bin/activate"
echo -e "   3. Ketik: streamlit run main_app.py"
echo
echo -e "${BLUE}🌐 Website akan terbuka di: http://localhost:8501${NC}"
echo

# Create run script
echo -e "${BLUE}📝 Membuat script run...${NC}"
cat > run_website.sh << 'EOF'
#!/bin/bash
echo "🚀 Menjalankan Website Clustering..."
source venv/bin/activate
streamlit run main_app.py
EOF

chmod +x run_website.sh
echo -e "${GREEN}✅ Script run_website.sh berhasil dibuat${NC}"
echo -e "${YELLOW}💡 Gunakan: ./run_website.sh untuk menjalankan website${NC}"
echo
