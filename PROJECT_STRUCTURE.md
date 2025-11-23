# 📂 项目结构说明

## 🎯 目录概览

```
ai-detective-game/
├── 📁 backend/          # FastAPI后端服务
├── 📁 frontend/         # React前端应用
├── 📁 database/         # 数据库脚本
├── 📁 tools/            # 工具脚本
├── 📁 data/             # 数据文件
├── 📁 docs/             # 文档
├── 📁 legacy/           # 旧版代码（仅供参考）
├── 📄 README.md         # 项目介绍
├── 📄 QUICK_START.md    # 快速启动指南
└── 📄 start_*.bat       # 启动脚本
```

---

## 📁 详细说明

### backend/ - 后端服务
**技术栈：** FastAPI + LangChain + PostgreSQL

```
backend/
├── main.py              # 主应用（案件、进度、角色、场景API）
├── chat_routes.py       # 聊天路由（对话、提示）
├── ai_service.py        # AI服务（LangChain集成）
├── requirements.txt     # Python依赖
└── .env.example        # 环境变量模板
```

**启动：**
```bash
cd backend
pip install -r requirements.txt
python main.py
```

**API文档：** http://localhost:8000/docs

---

### frontend/ - 前端应用
**技术栈：** React + Zustand + TailwindCSS + React Query

```
frontend/
├── src/
│   ├── api/            # API调用封装
│   ├── components/     # React组件
│   │   ├── ChatPanel.jsx
│   │   ├── CluePanel.jsx
│   │   ├── CharacterPanel.jsx
│   │   └── ScenePanel.jsx
│   ├── pages/          # 页面组件
│   │   ├── HomePage.jsx
│   │   └── GamePage.jsx
│   ├── store/          # Zustand状态管理
│   └── App.jsx         # 主应用
├── public/
└── package.json
```

**启动：**
```bash
cd frontend
npm install
npm start
```

**访问：** http://localhost:3000

---

### database/ - 数据库
**数据库：** PostgreSQL

```
database/
├── schema.sql              # 完整表结构
└── example_act_system.sql  # 示例数据
```

**初始化：**
```bash
psql -U postgres -c "CREATE DATABASE detective_game"
psql -U postgres -d detective_game -f database/schema.sql
psql -U postgres -d detective_game -f database/example_act_system.sql
```

---

### tools/ - 工具脚本
**用途：** 生成和管理游戏内容

```
tools/
├── complete_case_generator.py  # 生成完整案件
├── import_to_database.py       # 导入数据库
├── ai_optimizer.py             # AI优化案件
├── test_case_data.py           # 测试数据
├── ai_game_player.py           # 生成AI对话提示词
└── README.md                   # 工具说明
```

**使用：**
```bash
python tools/complete_case_generator.py
python tools/import_to_database.py data/complete_case.json
```

---

### data/ - 数据文件
**用途：** 存储案件数据

```
data/
├── case_template.json   # 案件模板
├── complete_case.json   # 完整案件数据
└── README.md            # 数据说明
```

**编辑：** 修改 `case_template.json` 创建新案件

---

### docs/ - 文档
**用途：** 项目文档

```
docs/
├── PROJECT_OVERVIEW.md         # 项目总览
├── README_SETUP.md             # 完整部署指南
├── 游戏系统设计文档.md          # 系统设计
├── STORY_GENERATION_GUIDE.md   # 故事生成指南
├── GAME_QUICK_START.md         # AI对话游戏指南
├── game_prompt.md              # AI对话提示词
└── CHANGELOG.md                # 更新日志
```

**阅读顺序：**
1. QUICK_START.md（根目录）
2. PROJECT_OVERVIEW.md
3. 游戏系统设计文档.md

---

### legacy/ - 旧版代码
**用途：** 仅供参考，不再维护

```
legacy/
├── game_logic_example.js
├── story_generator.js
├── story_generator_advanced.js
└── README.md
```

**状态：** 已被新架构替代

---

## 🚀 快速开始

### 1. 纯AI对话模式（0配置）
```bash
打开 docs/game_prompt.md → 复制到AI → 开始游戏
```

### 2. 完整Web应用（5分钟）
```bash
# 数据库
psql -U postgres -c "CREATE DATABASE detective_game"
psql -U postgres -d detective_game -f database/schema.sql

# 后端
cd backend && pip install -r requirements.txt
copy .env.example .env  # 配置后启动
python main.py

# 前端
cd frontend && npm install
npm start
```

---

## 📊 数据流

```
玩家 → React前端 → FastAPI后端 → PostgreSQL数据库
                      ↓
                  LangChain AI
```

---

## 🔧 开发工作流

### 创建新案件
```bash
1. 编辑 data/case_template.json
2. python tools/complete_case_generator.py
3. python tools/test_case_data.py data/complete_case.json
4. python tools/import_to_database.py data/complete_case.json
```

### 修改前端
```bash
1. 编辑 frontend/src/components/*.jsx
2. 保存自动热重载
```

### 修改后端
```bash
1. 编辑 backend/*.py
2. 重启服务
```

---

## 📝 命名规范

- **文件夹：** 小写，下划线分隔（如：`backend/`, `tools/`）
- **Python文件：** 小写，下划线分隔（如：`ai_service.py`）
- **JavaScript文件：** 驼峰命名（如：`ChatPanel.jsx`）
- **文档：** 大写，下划线分隔（如：`QUICK_START.md`）

---

## 🎯 核心文件

**必读：**
- `README.md` - 项目介绍
- `QUICK_START.md` - 快速启动
- `docs/PROJECT_OVERVIEW.md` - 项目总览

**开发：**
- `backend/main.py` - 后端入口
- `frontend/src/App.jsx` - 前端入口
- `database/schema.sql` - 数据库结构

**工具：**
- `tools/complete_case_generator.py` - 案件生成
- `tools/import_to_database.py` - 数据导入

---

## 💡 提示

- 所有命令从项目根目录运行
- 后端运行在 `http://localhost:8000`
- 前端运行在 `http://localhost:3000`
- 数据库默认名称：`detective_game`

---

**需要帮助？** 查看 `QUICK_START.md` 或 `docs/README_SETUP.md`
