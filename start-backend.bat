@echo off
echo 正在启动后端服务器...
cd /d "%~dp0backend"
pip install -r requirements.txt -q
python app.py
