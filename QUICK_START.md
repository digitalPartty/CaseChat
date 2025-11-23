# ⚡ 快速启动指南

## 🎯 两种游戏方式

### 方式1：纯AI对话（0配置，立即开始）

1. 打开 `docs/game_prompt.md`
2. 复制全部内容
3. 粘贴到 Claude/ChatGPT/Gemini
4. 开始游戏！

### 方式2：完整Web应用（需要5分钟配置）

## 📋 前置要求

- Python 3.8+
- Node.js 16+
- PostgreSQL 12+

## 🚀 5分钟快速部署

### 步骤1：数据库设置（1分钟）

```bash
# 创建数据库
psql -U postgres -c "CREATE DATABASE detective_game"

# 导入表结构
psql -U postgres -d detective_game -f database/schema.sql

# 导入示例数据（可选）
psql -U postgres -d detective_game -f database/example_act_system.sql
```

### 步骤2：后端设置（2分钟）

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
copy .env.example .env

# 编辑 .env 文件，填入：
# - 数据库配置
# - AI API Key（OpenAI/Claude/Gemini任选一个）
```

编辑 `backend/.env`：
```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=detective_game

AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
```

### 步骤3：前端设置（2分钟）

```bash
cd frontend

# 安装依赖
npm install
```

### 步骤4：启动服务

**Windows用户：**
```bash
# 终端1：启动后端
start_backend.bat

# 终端2：启动前端
start_frontend.bat
```

**Mac/Linux用户：**
```bash
# 终端1：启动后端
cd backend && python main.py

# 终端2：启动前端
cd frontend && npm start
```

### 步骤5：开始游戏

打开浏览器访问：`http://localhost:3000`

## 🎮 游戏操作

1. **选择案件** - 在首页选择一个案件
2. **与角色对话** - 点击"角色"标签，选择角色，开始对话
3. **调查场景** - 点击"场景"标签，选择场景，进行调查
4. **查看线索** - 右侧面板显示所有已发现的线索
5. **获取提示** - 卡住了？点击💡按钮获取提示

## 🔧 常见问题

### 后端启动失败

**问题：** 数据库连接失败
**解决：** 检查 `.env` 文件中的数据库配置

**问题：** AI API调用失败
**解决：** 确认API Key正确，且有足够配额

### 前端启动失败

**问题：** 端口被占用
**解决：** 修改端口或关闭占用端口的程序

**问题：** 无法连接后端
**解决：** 确认后端在 `http://localhost:8000` 运行

### 游戏中没有线索

**问题：** 数据库中没有案件数据
**解决：** 运行以下命令生成案件：

```bash
python tools/complete_case_generator.py
python tools/import_to_database.py data/complete_case.json
```

## 📚 更多文档

- **[完整部署指南](docs/README_SETUP.md)** - 详细的部署说明
- **[游戏系统设计](docs/游戏系统设计文档.md)** - 系统架构和设计理念
- **[故事生成指南](docs/STORY_GENERATION_GUIDE.md)** - 如何生成新案件

## 🎯 下一步

- 尝试与不同角色对话
- 调查所有场景
- 收集线索，推理真相
- 指认凶手！

祝你游戏愉快！🕵️‍♂️
