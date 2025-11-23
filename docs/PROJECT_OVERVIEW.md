# 🎮 AI侦探游戏系统 - 项目总览

## 📊 项目概述

这是一个创新的AI驱动侦探游戏系统，玩家通过自然对话触发线索，在多幕剧情中逐步揭露真相。

**技术栈：**
- 后端：FastAPI + LangChain + PostgreSQL
- 前端：React + Zustand + TailwindCSS
- AI：OpenAI GPT-4 / Anthropic Claude / Google Gemini

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        前端 (React)                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ 首页     │  │ 游戏页面 │  │ 角色面板 │  │ 线索面板 │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↕ REST API
┌─────────────────────────────────────────────────────────────┐
│                      后端 (FastAPI)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ 游戏逻辑     │  │ 对话处理     │  │ AI服务       │     │
│  │ - 进度管理   │  │ - 触发检测   │  │ - LangChain  │     │
│  │ - 幕转换     │  │ - 线索解锁   │  │ - 动态对话   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            ↕ SQL
┌─────────────────────────────────────────────────────────────┐
│                    数据库 (PostgreSQL)                       │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐   │
│  │ 案件 │ │ 角色 │ │ 线索 │ │ 场景 │ │ 幕   │ │ 进度 │   │
│  └──────┘ └──────┘ └──────┘ └──────┘ └──────┘ └──────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 📂 项目结构

```
ai-detective-game/
│
├── 📁 backend/                    # FastAPI后端
│   ├── main.py                   # 主应用（案件、进度、角色、场景API）
│   ├── chat_routes.py            # 聊天路由（对话、提示）
│   ├── ai_service.py             # AI服务（LangChain集成）
│   ├── requirements.txt          # Python依赖
│   └── .env.example             # 环境变量模板
│
├── 📁 frontend/                   # React前端
│   ├── src/
│   │   ├── api/
│   │   │   └── gameApi.js       # API调用封装
│   │   ├── components/
│   │   │   ├── ChatPanel.jsx    # 聊天面板
│   │   │   ├── CluePanel.jsx    # 线索面板
│   │   │   ├── CharacterPanel.jsx # 角色面板
│   │   │   └── ScenePanel.jsx   # 场景面板
│   │   ├── pages/
│   │   │   ├── HomePage.jsx     # 首页（选择案件）
│   │   │   └── GamePage.jsx     # 游戏主页面
│   │   ├── store/
│   │   │   └── gameStore.js     # Zustand状态管理
│   │   ├── App.jsx              # 主应用
│   │   └── index.js             # 入口文件
│   ├── package.json
│   └── tailwind.config.js
│
├── 📁 database/                   # 数据库
│   ├── schema.sql               # 完整表结构
│   └── example_act_system.sql   # 示例数据
│
├── 📁 工具脚本/
│   ├── complete_case_generator.py # 生成完整案件
│   ├── import_to_database.py     # 导入数据库
│   ├── ai_optimizer.py           # AI优化案件
│   └── test_case_data.py         # 测试数据
│
├── 📁 数据文件/
│   ├── case_template.json        # 案件模板
│   └── complete_case.json        # 完整案件数据
│
├── 📁 文档/
│   ├── README.md                 # 项目介绍
│   ├── QUICK_START.md            # 快速启动
│   ├── README_SETUP.md           # 完整部署指南
│   ├── 游戏系统设计文档.md        # 系统设计
│   ├── STORY_GENERATION_GUIDE.md # 故事生成指南
│   └── GAME_QUICK_START.md       # 游戏快速开始
│
└── 📁 启动脚本/
    ├── start_backend.bat         # Windows后端启动
    └── start_frontend.bat        # Windows前端启动
```

## 🎯 核心功能

### 1. 对话触发线索系统

**传统游戏：** 点击按钮选择问题
**本系统：** 自然对话触发线索

```
玩家："请问您知道钥匙在哪里吗？"
系统：检测关键词"钥匙" → 触发线索
NPC："其实...那天晚上我发现书房的钥匙不见了"
💡 获得新线索：失踪的书房钥匙
```

**实现方式：**
- 前端：ChatPanel.jsx 发送消息
- 后端：chat_routes.py 检查触发器
- AI：ai_service.py 生成动态回应

### 2. 多幕剧情结构

游戏分为3幕，自动推进：

**第一幕：案发现场**
- 初步调查
- 收集基础线索
- 询问第一发现人

**第二幕：深入调查**
- 发现矛盾
- 揭露秘密
- 收集关键证据

**第三幕：真相揭露**
- 指认凶手
- 还原真相
- 完成推理

**实现方式：**
- 数据库：acts 表定义每幕内容
- 后端：check_act_transition() 检查转换条件
- 前端：自动更新UI显示新幕内容

### 3. AI动态对话

每个角色都有独特的性格和秘密：

```python
# AI生成NPC回应
system_prompt = f"""
你正在扮演角色：{character['name']}
性格：{character['personality']}
秘密：{character['secrets']}
是否凶手：{character['is_killer']}

要求：
1. 按照角色性格回应
2. 如果是凶手，要隐瞒真相但可能留下破绽
3. 如果玩家已掌握证据，可以适当透露更多
"""
```

**实现方式：**
- LangChain：构建AI对话链
- 支持多个AI提供商（OpenAI/Claude/Gemini）
- 动态生成符合角色性格的回应

## 🔄 数据流

### 玩家发送消息流程

```
1. 玩家在ChatPanel输入消息
   ↓
2. 前端调用 gameApi.sendMessage()
   ↓
3. 后端 chat_routes.py 接收请求
   ↓
4. 获取玩家进度和角色信息
   ↓
5. ai_service.py 生成NPC回应
   ↓
6. 检查是否触发新线索
   ↓
7. 检查是否满足幕转换条件
   ↓
8. 返回结果（回应、新线索、幕转换）
   ↓
9. 前端更新UI（聊天历史、线索面板、幕信息）
```

### 线索触发流程

```
1. 玩家消息包含关键词
   ↓
2. check_dialogue_triggers() 匹配触发器
   ↓
3. 检查前置条件（已有线索、对话次数等）
   ↓
4. 条件满足 → 解锁新线索
   ↓
5. 更新 player_progress.clues_discovered
   ↓
6. 返回新线索信息
   ↓
7. 前端显示"💡 发现新线索"
```

## 🎨 前端组件说明

### HomePage.jsx
- 显示所有可用案件
- 玩家输入名称
- 选择案件开始游戏

### GamePage.jsx
- 主游戏界面
- 标签切换（对话/角色/场景）
- 显示当前幕和线索数量

### ChatPanel.jsx
- 聊天历史显示
- 消息输入框
- 获取提示按钮
- 实时显示NPC回应

### CharacterPanel.jsx
- 显示当前幕可对话的角色
- 角色信息（姓名、年龄、职业、性格）
- 选择角色进行对话

### ScenePanel.jsx
- 显示当前幕可调查的场景
- 场景描述和可调查物品
- 选择场景进行调查

### CluePanel.jsx
- 显示所有已发现的线索
- 线索搜索功能
- 线索详情展开
- 按重要性显示星级

## 🔌 API接口

### 游戏基础API

- `GET /cases` - 获取所有案件
- `POST /game/start` - 开始新游戏
- `GET /game/{session_id}/progress` - 获取游戏进度
- `GET /game/{session_id}/clues` - 获取已发现线索
- `GET /characters/{case_id}` - 获取角色列表
- `GET /scenes/{case_id}` - 获取场景列表

### 聊天API

- `POST /chat/message` - 发送聊天消息
- `GET /chat/hint/{session_id}` - 获取提示

## 🗄️ 数据库表结构

### 核心表

- **cases** - 案件信息（标题、描述、真相）
- **characters** - 角色信息（姓名、性格、秘密）
- **clues** - 线索信息（描述、类型、重要性）
- **scenes** - 场景信息（描述、可调查物品）
- **acts** - 幕信息（目标、可用资源）

### 关联表

- **dialogue_triggers** - 对话触发器（关键词→线索）
- **act_transitions** - 幕转换条件
- **player_progress** - 玩家进度
- **dialogue_logs** - 对话记录

## 🚀 部署方式

### 开发环境

```bash
# 后端
cd backend && python main.py

# 前端
cd frontend && npm start
```

### 生产环境

```bash
# 后端（使用gunicorn）
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app

# 前端（构建静态文件）
npm run build
# 使用nginx部署build文件夹
```

## 📈 扩展功能

### 已实现
- ✅ 对话触发线索
- ✅ 多幕剧情结构
- ✅ AI动态对话
- ✅ 进度保存
- ✅ 提示系统

### 计划中
- 🔲 多人协作模式
- 🔲 成就系统
- 🔲 排行榜
- 🔲 用户创作平台
- 🔲 移动端适配

## 📝 开发指南

### 添加新案件

1. 编辑 `case_template.json`
2. 运行 `python complete_case_generator.py`
3. 运行 `python import_to_database.py complete_case.json`

### 修改AI提示词

编辑 `backend/ai_service.py` 中的 `system_prompt`

### 自定义UI

前端使用TailwindCSS，直接修改组件中的类名

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

---

**开始你的侦探之旅！** 🕵️‍♂️✨
