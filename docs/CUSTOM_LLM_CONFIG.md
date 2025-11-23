# 🤖 自定义大模型配置指南

本系统支持任何兼容 OpenAI API 格式的大模型。

## 🎯 支持的模型

### 1. OpenAI 官方模型
- GPT-4
- GPT-3.5-turbo
- GPT-4-turbo

### 2. 国内大模型
- **DeepSeek** (deepseek-chat)
- **通义千问** (qwen-plus, qwen-turbo)
- **智谱AI** (glm-4, glm-3-turbo)
- **百川** (Baichuan2-Turbo)
- **MiniMax** (abab5.5-chat)

### 3. 本地模型
- **Ollama** (llama2, mistral, qwen 等)
- **LM Studio**
- **vLLM**
- **Text Generation WebUI**

### 4. 其他兼容 OpenAI API 的服务
- **Azure OpenAI**
- **OpenRouter**
- **Together AI**
- 任何实现了 OpenAI API 格式的服务

---

## ⚙️ 配置方法

编辑 `backend/.env` 文件：

### 方式1：使用 OpenAI 官方

```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-openai-key
OPENAI_BASE_URL=
OPENAI_MODEL=gpt-4
```

### 方式2：使用 DeepSeek

```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
```

### 方式3：使用通义千问

```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-qwen-key
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
OPENAI_MODEL=qwen-plus
```

### 方式4：使用智谱AI

```env
AI_PROVIDER=openai
OPENAI_API_KEY=your-zhipu-key
OPENAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
OPENAI_MODEL=glm-4
```

### 方式5：使用 Ollama（本地）

```env
AI_PROVIDER=openai
OPENAI_API_KEY=ollama  # 可以是任意值
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_MODEL=qwen2:7b
```

### 方式6：使用 LM Studio（本地）

```env
AI_PROVIDER=openai
OPENAI_API_KEY=lm-studio  # 可以是任意值
OPENAI_BASE_URL=http://localhost:1234/v1
OPENAI_MODEL=local-model
```

---

## 📋 配置参数说明

### AI_PROVIDER
- **值**: `openai` (使用 OpenAI 格式的 API)
- **说明**: 保持为 `openai` 即可，系统会根据 `OPENAI_BASE_URL` 自动适配

### OPENAI_API_KEY
- **必填**: 是
- **说明**: API 密钥
- **本地模型**: 可以填任意值（如 `ollama`, `local` 等）

### OPENAI_BASE_URL
- **必填**: 否（使用官方 OpenAI 时留空）
- **说明**: 自定义 API 地址
- **格式**: 必须以 `/v1` 结尾
- **示例**: 
  - `https://api.deepseek.com/v1`
  - `http://localhost:11434/v1`

### OPENAI_MODEL
- **必填**: 否（默认 `gpt-4`）
- **说明**: 模型名称
- **示例**: 
  - `gpt-4`
  - `deepseek-chat`
  - `qwen-plus`
  - `llama2:13b`

---

## 🚀 快速配置示例

### DeepSeek（推荐，性价比高）

1. 注册 DeepSeek 账号：https://platform.deepseek.com/
2. 获取 API Key
3. 配置 `.env`：

```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
```

4. 重启后端

---

### Ollama（本地免费）

1. 安装 Ollama：https://ollama.ai/
2. 下载模型：
```bash
ollama pull qwen2:7b
# 或
ollama pull llama2
```

3. 配置 `.env`：
```env
AI_PROVIDER=openai
OPENAI_API_KEY=ollama
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_MODEL=qwen2:7b
```

4. 重启后端

---

### 通义千问

1. 注册阿里云账号：https://dashscope.aliyun.com/
2. 获取 API Key
3. 配置 `.env`：

```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-qwen-key
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
OPENAI_MODEL=qwen-plus
```

4. 重启后端

---

## 🔧 测试配置

### 1. 检查后端日志

启动后端后，查看是否有错误：
```bash
cd backend
python main.py
```

### 2. 测试 API

访问 http://localhost:8000/docs

尝试调用 `/chat/message` 接口

### 3. 查看响应

如果配置正确，AI 会正常回应。如果有错误，检查：
- API Key 是否正确
- Base URL 是否正确（必须以 `/v1` 结尾）
- 模型名称是否正确
- 网络是否可以访问 API 地址

---

## 💡 常见问题

### Q: 如何知道我的模型是否兼容？

A: 只要模型提供商声称"兼容 OpenAI API"，就可以使用。测试方法：
```bash
curl https://your-api-url/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "model": "your-model",
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```

### Q: Base URL 应该填什么？

A: 通常是 API 文档中的"Base URL"或"Endpoint"，必须以 `/v1` 结尾。

常见格式：
- `https://api.provider.com/v1`
- `http://localhost:port/v1`

### Q: 本地模型需要 API Key 吗？

A: 大多数本地模型不需要真实的 API Key，可以填任意值（如 `local`, `ollama` 等）。

### Q: 如何切换模型？

A: 修改 `.env` 文件中的配置，然后重启后端：
```bash
# 停止后端（Ctrl+C）
# 修改 .env
# 重新启动
cd backend && python main.py
```

### Q: 支持流式输出吗？

A: 当前版本不支持流式输出，但可以在未来版本中添加。

---

## 📊 模型推荐

### 性价比排行

1. **DeepSeek** ⭐⭐⭐⭐⭐
   - 价格：极低
   - 质量：优秀
   - 速度：快
   - 推荐指数：⭐⭐⭐⭐⭐

2. **通义千问** ⭐⭐⭐⭐
   - 价格：低
   - 质量：良好
   - 速度：快
   - 推荐指数：⭐⭐⭐⭐

3. **Ollama (本地)** ⭐⭐⭐⭐
   - 价格：免费
   - 质量：中等（取决于模型）
   - 速度：中等（取决于硬件）
   - 推荐指数：⭐⭐⭐⭐

4. **GPT-4** ⭐⭐⭐
   - 价格：高
   - 质量：最优
   - 速度：中等
   - 推荐指数：⭐⭐⭐

---

## 🔗 相关链接

- **DeepSeek**: https://platform.deepseek.com/
- **通义千问**: https://dashscope.aliyun.com/
- **智谱AI**: https://open.bigmodel.cn/
- **Ollama**: https://ollama.ai/
- **LM Studio**: https://lmstudio.ai/

---

## 📝 配置模板

复制以下模板到 `backend/.env`：

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=detective_game

# AI服务配置
AI_PROVIDER=openai

# ========================================
# 选择你的模型（取消注释对应的配置）
# ========================================

# 方案1: DeepSeek（推荐）
# OPENAI_API_KEY=sk-your-deepseek-key
# OPENAI_BASE_URL=https://api.deepseek.com/v1
# OPENAI_MODEL=deepseek-chat

# 方案2: 通义千问
# OPENAI_API_KEY=sk-your-qwen-key
# OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
# OPENAI_MODEL=qwen-plus

# 方案3: Ollama（本地）
# OPENAI_API_KEY=ollama
# OPENAI_BASE_URL=http://localhost:11434/v1
# OPENAI_MODEL=qwen2:7b

# 方案4: OpenAI 官方
OPENAI_API_KEY=sk-your-openai-key
OPENAI_BASE_URL=
OPENAI_MODEL=gpt-4
```

---

**配置完成后，重启后端即可生效！** 🎉
