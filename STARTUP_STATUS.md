# 🚀 系统启动状态

## ✅ 已完成

### 1. 数据库 (PostgreSQL)
- **状态**: ✅ 运行中
- **容器**: mystery_case_postgres
- **端口**: 5432
- **数据库**: detective_game
- **表结构**: 已创建（12个表）

### 2. 后端 (FastAPI)
- **状态**: ✅ 运行中
- **进程ID**: 7
- **端口**: 8000
- **地址**: http://localhost:8000
- **API文档**: http://localhost:8000/docs

### 3. 前端 (React)
- **状态**: 🔄 正在安装依赖
- **进程ID**: 8
- **预计端口**: 3000
- **预计地址**: http://localhost:3000

---

## 📋 服务信息

### 数据库连接信息
```
Host: localhost
Port: 5432
Database: detective_game
User: postgres
Password: postgres
```

### 后端配置
```
backend/.env 已配置
AI_PROVIDER=openai
需要配置 OPENAI_API_KEY
```

---

## 🔄 下一步

### 1. 等待前端安装完成
前端依赖正在安装中，预计需要1-2分钟。

### 2. 启动前端
安装完成后运行：
```bash
cd frontend
npm start
```

### 3. 生成案件数据
```bash
python tools/complete_case_generator.py
python tools/import_to_database.py data/complete_case.json
```

### 4. 配置AI API Key
编辑 `backend/.env`，填入你的 OpenAI API Key：
```
OPENAI_API_KEY=sk-your-key-here
```

---

## 📊 进程管理

### 查看所有进程
```bash
docker ps                    # 查看Docker容器
```

### 停止服务
```bash
# 停止后端（进程ID: 7）
# 停止前端（进程ID: 8）
# 停止数据库
docker stop mystery_case_postgres
```

### 重启服务
```bash
# 启动数据库
docker start mystery_case_postgres

# 启动后端
cd backend && python main.py

# 启动前端
cd frontend && npm start
```

---

## 🌐 访问地址

- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **前端应用**: http://localhost:3000 (安装完成后)

---

## ⚠️ 注意事项

1. **AI API Key**: 后端需要配置 OpenAI API Key 才能使用AI功能
2. **案件数据**: 数据库目前是空的，需要生成并导入案件数据
3. **端口占用**: 确保 8000 和 3000 端口未被占用

---

**更新时间**: 2025-11-19 20:10
