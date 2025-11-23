@echo off
echo ========================================
echo Gemini Context Caching 配置向导
echo ========================================
echo.

echo 此脚本将帮助你配置 Gemini Context Caching
echo 这将降低 89%% 的 Token 成本！
echo.

:check_api_key
echo 步骤 1: 检查 Google API Key
echo ----------------------------------------
set /p api_key="请输入你的 Google API Key（或按回车跳过）: "

if "%api_key%"=="" (
    echo.
    echo 未输入 API Key，将使用现有配置
    echo 如需获取 API Key，请访问：
    echo https://makersuite.google.com/app/apikey
    echo.
) else (
    echo.
    echo 正在更新 .env 文件...
    
    REM 检查 .env 文件是否存在
    if not exist "backend\.env" (
        echo 创建新的 .env 文件...
        copy "backend\.env.example" "backend\.env"
    )
    
    REM 添加或更新 GOOGLE_API_KEY
    powershell -Command "(Get-Content backend\.env) -replace '^GOOGLE_API_KEY=.*', 'GOOGLE_API_KEY=%api_key%' | Set-Content backend\.env"
    
    REM 如果没有找到 GOOGLE_API_KEY 行，则添加
    findstr /C:"GOOGLE_API_KEY" backend\.env >nul
    if errorlevel 1 (
        echo GOOGLE_API_KEY=%api_key% >> backend\.env
    )
    
    echo ✅ API Key 已配置
)

echo.
echo 步骤 2: 启用 Context Caching
echo ----------------------------------------

REM 更新 USE_CONTEXT_CACHING
powershell -Command "(Get-Content backend\.env) -replace '^USE_CONTEXT_CACHING=.*', 'USE_CONTEXT_CACHING=true' | Set-Content backend\.env"

REM 如果没有找到，则添加
findstr /C:"USE_CONTEXT_CACHING" backend\.env >nul
if errorlevel 1 (
    echo. >> backend\.env
    echo # Gemini Context Caching >> backend\.env
    echo USE_CONTEXT_CACHING=true >> backend\.env
    echo CACHE_TTL_MINUTES=60 >> backend\.env
    echo GEMINI_MODEL=gemini-1.5-pro-002 >> backend\.env
)

echo ✅ Context Caching 已启用

echo.
echo 步骤 3: 安装依赖
echo ----------------------------------------
cd backend
pip install google-generativeai==0.3.2
cd ..

echo.
echo ========================================
echo 配置完成！
echo ========================================
echo.
echo 当前配置：
echo - USE_CONTEXT_CACHING: true
echo - CACHE_TTL_MINUTES: 60
echo - GEMINI_MODEL: gemini-1.5-pro-002
echo.
echo 下一步：
echo 1. 运行测试: cd backend ^&^& python test_gemini_caching.py
echo 2. 启动服务: start_all.bat
echo.
echo 详细文档: docs\GEMINI_CACHING_SETUP.md
echo.
pause
