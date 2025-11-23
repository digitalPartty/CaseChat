# 🚀 项目部署指南

## 技术栈

- **后端**: FastAPI + LangChain + PostgreSQL
- **前端**: React + Zustand + TailwindCSS + React Query

## 快速开始

### 1. 数据库设置

```bash
# 创建数据库
psql -U postgres -c "CREATE DATABASE detective_game"

# 导入表结构
psql -U postgres -d detective_game -f database/schema.sql

# 导入示例数据
psql -U postgres -d detective_game -f database/example_act_system.sql
```

### 2. 后端设置

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入数据库和AI API配置

# 启动后端服务
python main.py
```

后端将运行在 `http://localhost:8000`

### 3. 前端设置

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm start
```

前端将运行在 `http://localhost:3000`

## 环境变量配置

### 后端 `.env` 文件

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=detective_game

# AI服务配置（选择一个）
AI_PROVIDER=openai  # openai, anthropic, google

# OpenAI
OPENAI_API_KEY=sk-...

# Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-...

# Google Gemini
GOOGLE_API_KEY=...
```

## 项目结构

```
ai-detective-game/
├── backend/                    # FastAPI后端
│   ├── main.py                # 主应用和基础路由
│   ├── chat_routes.py         # 聊天相关路由
│   ├── ai_service.py          # LangChain AI服务
│   ├── requirements.txt       # Python依赖
│   └── .env.example          # 环境变量示例
├── frontend/                  # React前端
│   ├── src/
│   │   ├── api/              # API调用
│   │   ├── components/       # React组件
│   │   ├── pages/            # 页面组件
│   │   ├── store/            # Zustand状态管理
│   │   └── App.jsx           # 主应用
│   ├── package.json
│   └── tailwind.config.js
├── database/                  # 数据库文件
│   ├── schema.sql            # 数据库结构
│   └── example_act_system.sql # 示例数据
└── README_SETUP.md           # 本文件
```

## API文档

启动后端后，访问 `http://localhost:8000/docs` 查看自动生成的API文档。

## 主要功能

### 后端API

- `GET /cases` - 获取所有案件
- `POST /game/start` - 开始新游戏
- `GET /game/{session_id}/progress` - 获取游戏进度
- `GET /game/{session_id}/clues` - 获取已发现线索
- `GET /characters/{case_id}` - 获取角色列表
- `GET /scenes/{case_id}` - 获取场景列表
- `POST /chat/message` - 发送聊天消息
- `GET /chat/hint/{session_id}` - 获取提示

### 前端功能

- **首页**: 选择案件，开始游戏
- **游戏页面**:
  - 对话面板：与NPC对话，触发线索
  - 角色面板：查看和选择角色
  - 场景面板：调查场景
  - 线索面板：查看已发现的线索

## 开发提示

### 添加新案件

1. 使用 `complete_case_generator.py` 生成案件数据
2. 使用 `import_to_database.py` 导入数据库

### 自定义AI提示词

编辑 `backend/ai_service.py` 中的提示词模板。

### 修改UI样式

前端使用 TailwindCSS，可以直接在组件中修改类名。

## 故障排除

### 数据库连接失败

检查 `.env` 文件中的数据库配置是否正确。

### AI API调用失败

确保 API Key 正确，并且有足够的配额。

### 前端无法连接后端

检查后端是否在 `http://localhost:8000` 运行，CORS配置是否正确。

## 生产部署

### 后端

```bash
# 使用 gunicorn 部署
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

### 前端

```bash
# 构建生产版本
npm run build

# 使用 nginx 或其他静态服务器部署 build 文件夹
```

## 许可证

MIT License
