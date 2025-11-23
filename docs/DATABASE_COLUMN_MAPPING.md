# 📊 数据库列名映射表

## 重要提示

数据库表结构中的列名与后端代码中使用的名称需要保持一致。本文档记录了所有关键的列名映射关系。

---

## 🔑 主键统一规则

**所有表的主键统一使用 `id`**

❌ 错误：`case_id`, `character_id`, `clue_id`, `scene_id`  
✅ 正确：`id`

---

## 📋 表结构与列名映射

### 1. cases（案件表）

| 数据库列名 | 后端使用 | 说明 |
|-----------|---------|------|
| `id` | `case_id` | 主键，返回时重命名 |
| `title` | `title` | 案件标题 |
| `description` | `description` | 案件描述 |
| `difficulty` | `difficulty` | 难度 |
| `estimated_playtime` | `estimated_time` | 预计时长 |
| `worldbook_id` | - | 可选，外键 |

**SQL示例：**
```sql
SELECT id as case_id, title, description, difficulty, 
       estimated_playtime as estimated_time
FROM cases
```

---

### 2. characters（角色表）

| 数据库列名 | 后端使用 | 说明 |
|-----------|---------|------|
| `id` | `character_id` | 主键，返回时重命名 |
| `case_id` | `case_id` | 外键 |
| `name` | `name` | 角色名称 |
| `age` | `age` | 年龄 |
| `occupation` | `occupation` | 职业 |
| `personality` | `personality` | 性格 |

**SQL示例：**
```sql
SELECT id as character_id, name, age, occupation, personality
FROM characters
WHERE case_id = $1
```

---

### 3. clues（线索表）

| 数据库列名 | 后端使用 | 说明 |
|-----------|---------|------|
| `id` | `clue_id` | 主键，返回时重命名 |
| `case_id` | `case_id` | 外键 |
| `name` | `name` | 线索名称 |
| `description` | `description` | 线索描述 |
| `clue_type` | `clue_type` | 线索类型 |
| `importance` | `importance` | 重要性 |

**SQL示例：**
```sql
SELECT id as clue_id, name, description, clue_type, importance
FROM clues
WHERE id = ANY($1::int[])
```

---

### 4. scenes（场景表）

| 数据库列名 | 后端使用 | 说明 |
|-----------|---------|------|
| `id` | `scene_id` | 主键，返回时重命名 |
| `case_id` | `case_id` | 外键 |
| `scene_id` | - | 场景唯一标识符 |
| `scene_name` | `name` | ⚠️ 场景名称 |
| `description` | `description` | 场景描述 |

**⚠️ 注意：** 表中使用 `scene_name`，返回时重命名为 `name`

**SQL示例：**
```sql
SELECT id as scene_id, scene_name as name, description
FROM scenes
WHERE case_id = $1
```

---

### 5. player_progress（玩家进度表）

| 数据库列名 | 后端使用 | 说明 |
|-----------|---------|------|
| `id` | `session_id` | ⚠️ 主键，返回时重命名 |
| `player_id` | `player_id` | 玩家标识 |
| `case_id` | `case_id` | 外键 |
| `current_act_number` | `current_act_number` | 当前幕 |
| `clues_discovered` | `clues_discovered` | 已发现线索 |
| `characters_met` | `characters_met` | ⚠️ 已对话角色 |
| `started_at` | `started_at` | 开始时间 |

**⚠️ 注意：**
- 主键是 `id`，不是 `session_id`
- 使用 `characters_met`，不是 `characters_talked_to`

**SQL示例：**
```sql
-- 创建进度
INSERT INTO player_progress (player_id, case_id, current_act_number, clues_discovered, characters_met)
VALUES ($1, $2, 1, '{}', '{}')
RETURNING id

-- 查询进度
SELECT * FROM player_progress WHERE id = $1
```

---

### 6. dialogue_logs（对话记录表）

| 数据库列名 | 后端使用 | 说明 |
|-----------|---------|------|
| `id` | `id` | 主键 |
| `player_id` | `player_id` | ⚠️ 玩家标识 |
| `case_id` | `case_id` | 外键 |
| `character_id` | `character_id` | 角色ID |
| `player_message` | `player_message` | 玩家消息 |
| `npc_response` | `npc_response` | NPC回应 |

**⚠️ 注意：** 使用 `player_id`，不是 `session_id`

**SQL示例：**
```sql
INSERT INTO dialogue_logs (player_id, case_id, character_id, player_message, npc_response)
VALUES ($1, $2, $3, $4, $5)
```

---

### 7. acts（幕表）

| 数据库列名 | 后端使用 | 说明 |
|-----------|---------|------|
| `id` | `id` | 主键 |
| `case_id` | `case_id` | 外键 |
| `act_number` | `act_number` | 幕编号 |
| `act_name` | `act_name` | 幕名称 |
| `description` | `description` | 描述 |
| `objectives` | `objectives` | 目标 |
| `available_scenes` | `available_scenes` | 可用场景ID数组 |
| `available_characters` | `available_characters` | 可用角色ID数组 |
| `available_clues` | `available_clues` | 可用线索ID数组 |

---

## ⚠️ 常见错误

### 错误1：使用错误的主键名
```sql
❌ SELECT * FROM cases WHERE case_id = $1
✅ SELECT * FROM cases WHERE id = $1
```

### 错误2：使用错误的场景名称列
```sql
❌ SELECT name FROM scenes
✅ SELECT scene_name as name FROM scenes
```

### 错误3：使用错误的对话角色列
```sql
❌ SELECT characters_talked_to FROM player_progress
✅ SELECT characters_met FROM player_progress
```

### 错误4：使用错误的session_id
```sql
❌ INSERT INTO player_progress (...) RETURNING session_id
✅ INSERT INTO player_progress (...) RETURNING id
```

---

## 🔧 修复指南

### 如果遇到 "column does not exist" 错误

1. **查看错误信息**，确定是哪个表和列
2. **查看本文档**，找到正确的列名
3. **修改SQL查询**，使用正确的列名
4. **重启后端**

### 示例修复

**错误信息：**
```
column "characters_talked_to" does not exist
```

**修复步骤：**
1. 查看本文档 → `player_progress` 表
2. 找到正确列名 → `characters_met`
3. 修改代码：
```python
# 错误
progress['characters_talked_to']

# 正确
progress['characters_met']
```

---

## 📝 开发规范

### 1. 查询时使用别名
```sql
-- 推荐：使用别名统一接口
SELECT id as case_id, scene_name as name
FROM scenes
```

### 2. 插入时使用实际列名
```sql
-- 使用数据库中的实际列名
INSERT INTO player_progress (player_id, case_id, characters_met)
VALUES ($1, $2, $3)
```

### 3. 更新时使用实际列名
```sql
-- 使用数据库中的实际列名
UPDATE player_progress 
SET characters_met = $1
WHERE id = $2
```

---

## 🔍 快速参考

### 主键统一
- 所有表主键：`id`
- 返回时重命名：`case_id`, `character_id`, `clue_id`, `scene_id`

### 特殊列名
- `scenes.scene_name` → 返回为 `name`
- `cases.estimated_playtime` → 返回为 `estimated_time`
- `player_progress.characters_met` （不是 `characters_talked_to`）
- `player_progress.id` → 返回为 `session_id`

### 外键关系
- 所有外键统一使用 `case_id` 指向 `cases.id`
- 角色外键使用 `character_id` 指向 `characters.id`

---

**更新时间**: 2024-11-19  
**维护者**: 开发团队

**如有疑问，请参考 `database/schema.sql` 获取最新的表结构定义。**
