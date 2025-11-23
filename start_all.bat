@echo off
echo ========================================
echo   AI侦探游戏系统 - 一键启动
echo ========================================
echo.

echo [1/4] 启动PostgreSQL数据库...
docker-compose up -d postgres
if %errorlevel% neq 0 (
    echo 错误: Docker启动失败，请确保Docker Desktop正在运行
    pause
    exit /b 1
)

echo.
echo [2/4] 等待数据库就绪...
timeout /t 10 /nobreak

echo.
echo [3/4] 启动后端服务...
start "AI侦探游戏 - 后端" cmd /k "cd backend && python main.py"

echo.
echo [4/4] 启动前端服务...
timeout /t 3 /nobreak
start "AI侦探游戏 - 前端" cmd /k "cd frontend && npm start"

echo.
echo ========================================
echo   启动完成！
echo ========================================
echo.
echo 后端地址: http://localhost:8000
echo 前端地址: http://localhost:3000
echo API文档: http://localhost:8000/docs
echo.
echo 按任意键关闭此窗口...
pause
