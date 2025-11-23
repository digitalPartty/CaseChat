@echo off
echo ========================================
echo   AI侦探游戏系统 - 停止服务
echo ========================================
echo.

echo [1/2] 停止Docker容器...
docker-compose down

echo.
echo [2/2] 停止后端和前端进程...
taskkill /FI "WINDOWTITLE eq AI侦探游戏 - 后端*" /F 2>nul
taskkill /FI "WINDOWTITLE eq AI侦探游戏 - 前端*" /F 2>nul

echo.
echo ========================================
echo   所有服务已停止
echo ========================================
echo.
pause
