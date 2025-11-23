# 🛠️ 工具脚本

这个文件夹包含用于生成和管理游戏内容的工具脚本。

## 📝 脚本说明

### complete_case_generator.py
**功能：** 生成完整的案件数据

**使用方法：**
```bash
python tools/complete_case_generator.py
```

**输出：** `data/complete_case.json` - 包含案件、角色、线索、场景、幕、触发器等完整数据

---

### import_to_database.py
**功能：** 将案件数据导入PostgreSQL数据库

**使用方法：**
```bash
python tools/import_to_database.py data/complete_case.json
```

**前置条件：**
- 数据库已创建
- 表结构已导入（`database/schema.sql`）

---

### ai_optimizer.py
**功能：** 使用AI优化案件内容

**使用方法：**
```bash
python tools/ai_optimizer.py data/complete_case.json
```

**功能：**
- 检查逻辑一致性
- 优化对话和描述
- 生成更自然的触发器关键词

---

### test_case_data.py
**功能：** 测试案件数据的完整性和一致性

**使用方法：**
```bash
python tools/test_case_data.py data/complete_case.json
```

**检查项：**
- 数据结构完整性
- 引用关系正确性
- 逻辑一致性

---

### ai_game_player.py
**功能：** 生成AI对话游戏的提示词

**使用方法：**
```bash
python tools/ai_game_player.py data/complete_case.json
```

**输出：** 可直接复制到AI聊天工具的提示词

---

## 🔄 典型工作流

### 创建新案件

```bash
# 1. 编辑案件模板
# 编辑 data/case_template.json

# 2. 生成完整案件数据
python tools/complete_case_generator.py

# 3. 测试数据
python tools/test_case_data.py data/complete_case.json

# 4. AI优化（可选）
python tools/ai_optimizer.py data/complete_case.json

# 5. 导入数据库
python tools/import_to_database.py data/complete_case.json
```

### 生成AI对话游戏

```bash
# 生成提示词
python tools/ai_game_player.py data/complete_case.json

# 复制输出的提示词到AI聊天工具
```

---

## 📋 依赖

这些脚本需要以下Python包：
- `psycopg2` 或 `asyncpg` - 数据库连接
- `json` - JSON处理（标准库）
- `os`, `sys` - 系统操作（标准库）

安装依赖：
```bash
pip install psycopg2-binary
# 或
pip install asyncpg
```

---

## 💡 提示

- 所有脚本都假设从项目根目录运行
- 数据文件默认在 `data/` 目录
- 确保数据库配置正确（环境变量或配置文件）
