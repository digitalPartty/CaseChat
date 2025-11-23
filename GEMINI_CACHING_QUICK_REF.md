# Gemini Context Caching 快速参考 🚀

## ⚡ 5 分钟快速启动

```bash
# 1. 配置（自动）
configure_gemini_caching.bat

# 2. 测试
cd backend && python test_gemini_caching.py

# 3. 启动
start_all.bat
```

## 📋 配置清单

### 必需配置（backend/.env）

```bash
# Google API Key（必需）
GOOGLE_API_KEY=your_api_key_here

# 启用 Caching
USE_CONTEXT_CACHING=true
```

### 可选配置

```bash
# 缓存有效期（分钟）
CACHE_TTL_MINUTES=60

# 模型选择
GEMINI_MODEL=gemini-1.5-pro-002
```

## 💰 成本速查

| 对话次数 | 传统方式 | Gemini Caching | 节省 |
|---------|---------|----------------|------|
| 100 次 | $10.13 | $1.13 | 89% |
| 1,000 次 | $101.25 | $11.25 | 89% |
| 10,000 次 | $1,012.50 | $112.50 | 89% |

## 🎮 使用场景

### ✅ 适合使用

- 多轮对话（> 5 次/角色）
- 多个角色（> 5 个）
- 长时间会话（> 30 分钟）
- 需要角色记忆

### ❌ 不太适合

- 单次对话
- 极短会话（< 5 分钟）
- 频繁更新角色设定

## 🔧 常用命令

### 配置
```bash
# 自动配置
configure_gemini_caching.bat

# 手动安装依赖
cd backend
pip install google-generativeai==0.3.2
```

### 测试
```bash
# 运行测试
cd backend
python test_gemini_caching.py
```

### 启动/停止
```bash
# 启动所有服务
start_all.bat

# 停止所有服务
stop_all.bat
```

### 切换服务
```bash
# 启用 Caching
# 编辑 backend/.env
USE_CONTEXT_CACHING=true

# 禁用 Caching
USE_CONTEXT_CACHING=false
```

## 🐛 快速故障排除

### 问题：找不到 API Key
```bash
# 解决方案
1. 获取 API Key: https://makersuite.google.com/app/apikey
2. 添加到 backend/.env: GOOGLE_API_KEY=your_key
3. 重启服务
```

### 问题：缓存创建失败
```bash
# 检查清单
□ API Key 是否正确
□ 模型是否支持 Caching
□ 网络连接是否正常
```

### 问题：测试失败
```bash
# 解决方案
cd backend
pip install google-generativeai==0.3.2
python test_gemini_caching.py
```

## 📊 监控

### 查看日志
启动时应看到：
```
✅ Using Gemini Context Caching Service
✅ Created cache for character: 爱丽丝 (ID: 1)
```

### 查看成本
访问：https://makersuite.google.com/app/apikey

## 🎯 最佳实践

### 开发环境
```bash
GEMINI_MODEL=gemini-1.5-flash-002  # 更快更便宜
CACHE_TTL_MINUTES=30               # 短 TTL
```

### 生产环境
```bash
GEMINI_MODEL=gemini-1.5-pro-002    # 更高质量
CACHE_TTL_MINUTES=60               # 中等 TTL
```

## 📚 文档链接

- **[详细配置指南](docs/GEMINI_CACHING_SETUP.md)**
- **[成本对比分析](docs/CACHING_COMPARISON.md)**
- **[实施完成报告](GEMINI_CACHING_IMPLEMENTATION.md)**
- **[游戏流程设计](docs/GAME_FLOW_SYSTEM_PROMPT.md)**

## 💡 关键优势

- ✅ 降低 89% Token 成本
- ✅ 自动对话记忆
- ✅ 角色一致性保证
- ✅ 提升响应速度
- ✅ 易于配置使用

## 🎉 立即开始

```bash
configure_gemini_caching.bat
```

---

**享受低成本、高质量的 AI 对话体验！** 🚀✨
