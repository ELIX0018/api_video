@echo off
echo 正在启动前端服务器...
cd /d "%~dp0frontend"
if not exist "node_modules" (
    echo 正在安装依赖...
    npm install
)
npm run dev
