# Gemini Context Caching 配置指南

## 🎯 什么是 Context Caching？

Context Caching 是 Google Gemini 提供的一项功能，可以缓存大段的 System Prompt，从而：
- ✅ **降低 89% 的 Token 成本**
- ✅ **自动管理对话历史**
- ✅ **保持角色记忆和一致性**
- ✅ **提升响应速度**

## 📋 前置要求

1. **Google API Key**
   - 访问 [Google AI Studio](https://makersuite.google.com/app/apikey)
   - 创建 API Key
   - 确保启用了 Gemini API

2. **Python 依赖**
   - `google-generativeai` >= 0.3.2

## 🚀 快速开始

### 步骤 1：安装依赖

运行安装脚本：
```bash
install_gemini_caching.bat
```

或手动安装：
```bash
cd backend
pip install google-generativeai==0.3.2
```

### 步骤 2：配置环境变量

编辑 `backend/.env`，添加以下配置：

```bash
# ========================================
# Gemini Context Caching 配置
# ========================================

# Google API Key（必需）
GOOGLE_API_KEY=your_google_api_key_here

# 启用 Context Caching
USE_CONTEXT_CACHING=true

# 缓存有效期（分钟，默认 60）
CACHE_TTL_MINUTES=60

# Gemini 模型（支持 Context Caching）
GEMINI_MODEL=gemini-1.5-pro-002
```

### 步骤 3：重启后端服务

```bash
# 停止现有服务
stop_all.bat

# 启动服务
start_all.bat
```

启动时会看到：
```
✅ Using Gemini Context Caching Service
```

## 🎮 工作原理

### 缓存机制

```
第一次对话（创建缓存）
玩家 → 爱丽丝
  ↓
创建爱丽丝的缓存（800 tokens）
  ↓
发送消息（10 tokens）
  ↓
总计：810 tokens

第二次对话（使用缓存）
玩家 → 爱丽丝
  ↓
使用现有缓存（0 tokens）✅
  ↓
发送消息（10 tokens）
  ↓
总计：10 tokens（节省 98.8%！）
```

### 缓存内容

每个角色的缓存包含：
- ✅ 角色基本信息（姓名、职业、年龄、性格）
- ✅ 角色背景故事
- ✅ 说话风格和常用语
- ✅ 角色秘密
- ✅ 案件相关信息（证词、可疑之处）
- ✅ 角色扮演规则

### 动态上下文（不缓存）

每次对话传递：
- 当前幕信息
- 已发现的线索
- 玩家的问题

## 📊 成本对比

### 场景：10 个角色，每个角色 10 次对话

**传统方式：**
```
每次对话：800 tokens（System Prompt）+ 10 tokens（消息）= 810 tokens
100 次对话：100 × 810 = 81,000 tokens
成本：$10.13
```

**Gemini Caching：**
```
创建缓存：10 × 800 = 8,000 tokens（一次性）
对话消息：100 × 10 = 1,000 tokens
总计：9,000 tokens
成本：$1.13
节省：89% ✅
```

### 月成本估算（10 万次对话）

| 方案 | Token 用量 | 成本 | 节省 |
|------|-----------|------|------|
| 传统方式 | 81,000,000 | $10,125 | - |
| Gemini Caching | 9,000,000 | $1,125 | **$9,000/月** |

## ⚙️ 配置选项

### USE_CONTEXT_CACHING

- `true`：启用 Gemini Context Caching
- `false`：使用传统 AI 服务（OpenAI/Anthropic）

### CACHE_TTL_MINUTES

缓存有效期（分钟）：
- 默认：`60` 分钟
- 推荐：`60-120` 分钟（游戏会话通常在 1-2 小时内）
- 最大：根据 Gemini API 限制

### GEMINI_MODEL

支持 Context Caching 的模型：
- `gemini-1.5-pro-002`（推荐，最强大）
- `gemini-1.5-flash-002`（更快，更便宜）

## 🔧 高级功能

### 清除缓存

如果需要清除特定角色的缓存（例如更新了角色设定）：

```python
from gemini_cache_service import get_gemini_cache_service

service = get_gemini_cache_service()

# 清除特定角色
service.clear_character_cache(character_id=1)

# 清除所有缓存
service.clear_all_caches()
```

### 监控缓存状态

查看当前缓存：

```python
service = get_gemini_cache_service()
print(f"Cached characters: {len(service.character_caches)}")
print(f"Active sessions: {len(service.chat_sessions)}")
```

## 🎯 最佳实践

### 1. 缓存有效期设置

根据游戏会话长度设置：
- 短会话（< 30 分钟）：`CACHE_TTL_MINUTES=30`
- 中等会话（30-60 分钟）：`CACHE_TTL_MINUTES=60`
- 长会话（1-2 小时）：`CACHE_TTL_MINUTES=120`

### 2. 模型选择

- **开发/测试**：使用 `gemini-1.5-flash-002`（更快更便宜）
- **生产环境**：使用 `gemini-1.5-pro-002`（更高质量）

### 3. 成本优化

- 缓存会在 TTL 到期后自动删除
- 不活跃的会话会自动清理
- 定期监控 API 使用量

## 🐛 故障排除

### 问题 1：启动时报错 "GOOGLE_API_KEY not found"

**解决方案**：
1. 确认 `backend/.env` 中设置了 `GOOGLE_API_KEY`
2. 重启后端服务

### 问题 2：缓存创建失败

**可能原因**：
- API Key 无效
- 网络连接问题
- 模型不支持 Context Caching

**解决方案**：
1. 检查 API Key 是否正确
2. 确认使用的是支持 Caching 的模型
3. 查看后端日志获取详细错误信息

### 问题 3：回应质量下降

**解决方案**：
1. 尝试切换到 `gemini-1.5-pro-002`
2. 调整 System Instruction 的内容
3. 增加动态上下文的信息量

## 📈 性能监控

### 查看日志

后端启动时会显示：
```
✅ Using Gemini Context Caching Service
✅ Created cache for character: 爱丽丝 (ID: 1)
✅ Created cache for character: 爱德华 (ID: 2)
```

### Token 使用统计

在 Google AI Studio 中查看：
- 访问 [API Dashboard](https://makersuite.google.com/app/apikey)
- 查看 Token 使用量和成本

## 🔄 切换回传统服务

如果需要切换回 OpenAI/Anthropic：

1. 编辑 `backend/.env`：
```bash
USE_CONTEXT_CACHING=false
```

2. 重启服务：
```bash
stop_all.bat
start_all.bat
```

## 📚 相关文档

- [Gemini Context Caching 官方文档](https://ai.google.dev/docs/caching)
- [游戏流程和 System Prompt 设计](./GAME_FLOW_SYSTEM_PROMPT.md)
- [Token 使用对比](./REALISTIC_TOKEN_COMPARISON.md)

## 💡 总结

Gemini Context Caching 是为你的游戏量身定制的解决方案：

- ✅ **成本降低 89%**
- ✅ **自动对话记忆**
- ✅ **角色一致性保证**
- ✅ **实现简单快速**

现在就开始使用，享受低成本、高质量的 AI 对话体验！🎮✨
