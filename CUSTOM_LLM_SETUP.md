# 🤖 自定义大模型配置完成

## ✅ 已完成的工作

### 1. 修改后端代码
- ✅ 更新 `backend/ai_service.py` 支持自定义 base_url
- ✅ 支持任何兼容 OpenAI API 格式的大模型

### 2. 更新配置文件
- ✅ 更新 `backend/.env` 添加自定义配置项
  - `OPENAI_BASE_URL` - 自定义 API 地址
  - `OPENAI_MODEL` - 自定义模型名称

### 3. 创建文档
- ✅ `docs/CUSTOM_LLM_CONFIG.md` - 详细配置指南
- ✅ `configure_llm.bat` - 配置向导脚本

---

## 🚀 快速配置

### 方式1：使用配置向导（推荐）

双击运行 `configure_llm.bat`，按照提示选择模型并输入配置。

### 方式2：手动编辑配置文件

编辑 `backend/.env`：

```env
# AI服务配置
AI_PROVIDER=openai

# 自定义配置
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://your-api-url/v1
OPENAI_MODEL=your-model-name
```

---

## 📋 支持的模型

### 国内大模型（推荐）

#### DeepSeek ⭐⭐⭐⭐⭐
```env
OPENAI_API_KEY=sk-your-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
```

#### 通义千问 ⭐⭐⭐⭐
```env
OPENAI_API_KEY=sk-your-key
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
OPENAI_MODEL=qwen-plus
```

#### 智谱AI ⭐⭐⭐⭐
```env
OPENAI_API_KEY=your-key
OPENAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
OPENAI_MODEL=glm-4
```

### 本地模型（免费）

#### Ollama ⭐⭐⭐⭐
```env
OPENAI_API_KEY=ollama
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_MODEL=qwen2:7b
```

#### LM Studio ⭐⭐⭐
```env
OPENAI_API_KEY=lm-studio
OPENAI_BASE_URL=http://localhost:1234/v1
OPENAI_MODEL=local-model
```

---

## 🔧 配置说明

### OPENAI_API_KEY
- **必填**
- 你的 API 密钥
- 本地模型可以填任意值

### OPENAI_BASE_URL
- **可选**（使用官方 OpenAI 时留空）
- 自定义 API 地址
- **必须以 `/v1` 结尾**

### OPENAI_MODEL
- **可选**（默认 `gpt-4`）
- 模型名称
- 根据你使用的服务填写对应的模型名

---

## 🎯 使用步骤

### 1. 配置模型

**方式A：使用配置向导**
```bash
configure_llm.bat
```

**方式B：手动编辑**
```bash
# 编辑 backend/.env
notepad backend\.env
```

### 2. 重启后端

如果后端正在运行，需要重启：
```bash
# 停止后端（Ctrl+C）
# 重新启动
cd backend
python main.py
```

### 3. 测试

访问 http://localhost:8000/docs 测试 API

---

## 💡 示例配置

### 使用 DeepSeek（推荐）

1. 注册 DeepSeek：https://platform.deepseek.com/
2. 获取 API Key
3. 配置：

```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-abc123...
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
```

4. 重启后端

### 使用 Ollama（本地免费）

1. 安装 Ollama：https://ollama.ai/
2. 下载模型：
```bash
ollama pull qwen2:7b
```

3. 配置：
```env
AI_PROVIDER=openai
OPENAI_API_KEY=ollama
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_MODEL=qwen2:7b
```

4. 重启后端

---

## 📚 相关文档

- **[详细配置指南](docs/CUSTOM_LLM_CONFIG.md)** - 所有支持的模型和配置方法
- **[快速启动](QUICK_START.md)** - 系统启动指南
- **[项目总览](docs/PROJECT_OVERVIEW.md)** - 系统架构说明

---

## ⚠️ 注意事项

1. **Base URL 格式**：必须以 `/v1` 结尾
2. **模型名称**：必须与服务商提供的名称一致
3. **API Key**：确保有足够的配额
4. **网络连接**：确保可以访问 API 地址
5. **重启服务**：修改配置后必须重启后端

---

## 🔍 故障排除

### 问题1：连接失败

**检查**：
- Base URL 是否正确
- 网络是否可以访问
- 端口是否正确

### 问题2：认证失败

**检查**：
- API Key 是否正确
- API Key 是否有效
- 是否有足够的配额

### 问题3：模型不存在

**检查**：
- 模型名称是否正确
- 是否有权限使用该模型

---

**配置完成后，系统即可使用你的自定义大模型！** 🎉
