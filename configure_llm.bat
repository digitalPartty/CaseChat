@echo off
chcp 65001 >nul
echo ========================================
echo   AI侦探游戏 - 大模型配置向导
echo ========================================
echo.

echo 请选择你要使用的大模型：
echo.
echo [1] OpenAI GPT-4（官方）
echo [2] DeepSeek（推荐，性价比高）
echo [3] 通义千问（阿里云）
echo [4] Ollama（本地免费）
echo [5] 自定义 OpenAI 格式 API
echo [0] 退出
echo.

set /p choice="请输入选项 (0-5): "

if "%choice%"=="0" goto :end
if "%choice%"=="1" goto :openai
if "%choice%"=="2" goto :deepseek
if "%choice%"=="3" goto :qwen
if "%choice%"=="4" goto :ollama
if "%choice%"=="5" goto :custom

echo 无效选项！
pause
exit /b 1

:openai
echo.
echo ========================================
echo   配置 OpenAI GPT-4
echo ========================================
echo.
set /p api_key="请输入你的 OpenAI API Key: "
(
echo # 数据库配置
echo DB_HOST=localhost
echo DB_PORT=5432
echo DB_USER=postgres
echo DB_PASSWORD=postgres
echo DB_NAME=detective_game
echo.
echo # AI服务配置
echo AI_PROVIDER=openai
echo OPENAI_API_KEY=%api_key%
echo OPENAI_BASE_URL=
echo OPENAI_MODEL=gpt-4
) > backend\.env
echo.
echo ✅ 配置完成！使用 OpenAI GPT-4
goto :success

:deepseek
echo.
echo ========================================
echo   配置 DeepSeek
echo ========================================
echo.
echo 1. 访问 https://platform.deepseek.com/ 注册账号
echo 2. 获取 API Key
echo.
set /p api_key="请输入你的 DeepSeek API Key: "
(
echo # 数据库配置
echo DB_HOST=localhost
echo DB_PORT=5432
echo DB_USER=postgres
echo DB_PASSWORD=postgres
echo DB_NAME=detective_game
echo.
echo # AI服务配置
echo AI_PROVIDER=openai
echo OPENAI_API_KEY=%api_key%
echo OPENAI_BASE_URL=https://api.deepseek.com/v1
echo OPENAI_MODEL=deepseek-chat
) > backend\.env
echo.
echo ✅ 配置完成！使用 DeepSeek
goto :success

:qwen
echo.
echo ========================================
echo   配置 通义千问
echo ========================================
echo.
echo 1. 访问 https://dashscope.aliyun.com/ 注册账号
echo 2. 获取 API Key
echo.
set /p api_key="请输入你的通义千问 API Key: "
(
echo # 数据库配置
echo DB_HOST=localhost
echo DB_PORT=5432
echo DB_USER=postgres
echo DB_PASSWORD=postgres
echo DB_NAME=detective_game
echo.
echo # AI服务配置
echo AI_PROVIDER=openai
echo OPENAI_API_KEY=%api_key%
echo OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
echo OPENAI_MODEL=qwen-plus
) > backend\.env
echo.
echo ✅ 配置完成！使用通义千问
goto :success

:ollama
echo.
echo ========================================
echo   配置 Ollama（本地模型）
echo ========================================
echo.
echo 1. 确保已安装 Ollama: https://ollama.ai/
echo 2. 下载模型: ollama pull qwen2:7b
echo.
set /p model="请输入模型名称 (默认 qwen2:7b): "
if "%model%"=="" set model=qwen2:7b
(
echo # 数据库配置
echo DB_HOST=localhost
echo DB_PORT=5432
echo DB_USER=postgres
echo DB_PASSWORD=postgres
echo DB_NAME=detective_game
echo.
echo # AI服务配置
echo AI_PROVIDER=openai
echo OPENAI_API_KEY=ollama
echo OPENAI_BASE_URL=http://localhost:11434/v1
echo OPENAI_MODEL=%model%
) > backend\.env
echo.
echo ✅ 配置完成！使用 Ollama - %model%
goto :success

:custom
echo.
echo ========================================
echo   配置自定义 OpenAI 格式 API
echo ========================================
echo.
set /p api_key="请输入 API Key: "
set /p base_url="请输入 Base URL (必须以 /v1 结尾): "
set /p model="请输入模型名称: "
(
echo # 数据库配置
echo DB_HOST=localhost
echo DB_PORT=5432
echo DB_USER=postgres
echo DB_PASSWORD=postgres
echo DB_NAME=detective_game
echo.
echo # AI服务配置
echo AI_PROVIDER=openai
echo OPENAI_API_KEY=%api_key%
echo OPENAI_BASE_URL=%base_url%
echo OPENAI_MODEL=%model%
) > backend\.env
echo.
echo ✅ 配置完成！使用自定义模型
goto :success

:success
echo.
echo ========================================
echo   配置已保存到 backend\.env
echo ========================================
echo.
echo 下一步：
echo 1. 重启后端服务
echo 2. 测试 AI 功能
echo.
echo 查看详细配置说明：docs\CUSTOM_LLM_CONFIG.md
echo.

:end
pause
