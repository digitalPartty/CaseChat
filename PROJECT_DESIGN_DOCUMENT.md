# 🎮 AI 侦探游戏系统 - 完整项目设计文档

> **版本：** 2.0  
> **最后更新：** 2025-11-23  
> **文档类型：** 完整项目设计文档

---

## 📋 文档目录

1. [项目概述](#1-项目概述)
2. [系统架构](#2-系统架构)
3. [核心设计理念](#3-核心设计理念)
4. [技术栈](#4-技术栈)
5. [数据库设计](#5-数据库设计)
6. [游戏流程设计](#6-游戏流程设计)
7. [AI 集成方案](#7-ai-集成方案)
8. [前端设计](#8-前端设计)
9. [后端 API 设计](#9-后端-api-设计)
10. [核心功能实现](#10-核心功能实现)
11. [成本优化方案](#11-成本优化方案)
12. [部署方案](#12-部署方案)
13. [扩展性设计](#13-扩展性设计)
14. [性能优化](#14-性能优化)
15. [安全性设计](#15-安全性设计)

---

## 1. 项目概述

### 1.1 项目定位

**AI 侦探游戏系统** 是一个基于自然语言对话的互动式侦探推理游戏平台。玩家通过与 AI 驱动的 NPC 角色对话，收集线索，推理案件真相。

### 1.2 核心特点

- 🎭 **自然对话交互** - 不是菜单选择，而是真实的自然语言对话
- 💡 **对话触发线索** - 玩家说出关键词自动解锁线索
- 🎬 **多幕剧情结构** - 3 幕式推进，自动转换
- 🤖 **AI 驱动内容** - 动态生成角色回应，保持一致性
- 💰 **成本优化** - 使用 Gemini Context Caching 降低 89% Token 成本
- 🧠 **智能记忆** - 角色记住所有对话历史，保持连贯性

### 1.3 目标用户

- 推理游戏爱好者
- 互动小说玩家
- AI 对话体验探索者
- 剧本杀/狼人杀玩家

### 1.4 核心价值

- **沉浸式体验** - 真实的对话互动，不是固定选项
- **无限可能** - AI 生成内容，每次游戏都不同
- **低成本运营** - Context Caching 技术降低 89% 成本
- **易于扩展** - 模块化设计，轻松添加新案件

---


## 2. 系统架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                         前端层 (React)                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ 对话面板 │  │ 线索面板 │  │ 角色面板 │  │ 场景面板 │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
│         │              │              │              │          │
│         └──────────────┴──────────────┴──────────────┘          │
│                         │                                        │
│                    React Query                                   │
└─────────────────────────┼────────────────────────────────────────┘
                          │ HTTP/WebSocket
┌─────────────────────────┼────────────────────────────────────────┐
│                    后端层 (FastAPI)                              │
│  ┌──────────────────────┴─────────────────────────┐             │
│  │              API 路由层                         │             │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐        │             │
│  │  │ 聊天API │  │ 进度API │  │ 案件API │        │             │
│  │  └─────────┘  └─────────┘  └─────────┘        │             │
│  └──────────────────┬───────────────────────────┘              │
│                     │                                            │
│  ┌──────────────────┴───────────────────────────┐              │
│  │           业务逻辑层                          │              │
│  │  ┌──────────────┐  ┌──────────────┐         │              │
│  │  │ AI 服务      │  │ 游戏逻辑     │         │              │
│  │  │ - 标准服务   │  │ - 线索触发   │         │              │
│  │  │ - Caching服务│  │ - 幕转换     │         │              │
│  │  └──────────────┘  └──────────────┘         │              │
│  └──────────────────┬───────────────────────────┘              │
└─────────────────────┼────────────────────────────────────────────┘
                      │
┌─────────────────────┼────────────────────────────────────────────┐
│                数据层                                             │
│  ┌───────────────┐         ┌──────────────────┐                 │
│  │  PostgreSQL   │         │  AI 服务         │                 │
│  │  - 案件数据   │         │  - OpenAI        │                 │
│  │  - 角色数据   │         │  - Gemini        │                 │
│  │  - 线索数据   │         │  - Anthropic     │                 │
│  │  - 玩家进度   │         │  - 自定义模型    │                 │
│  └───────────────┘         └──────────────────┘                 │
└───────────────────────────────────────────────────────────────────┘
```

### 2.2 架构特点

#### 2.2.1 单 Agent 多角色架构

```
传统多 Agent 架构：
玩家 → Agent1(爱丽丝) → LLM1
     → Agent2(爱德华) → LLM2
     → Agent3(管家)   → LLM3
     → Agent4(神父)   → LLM4

我们的混合架构：
玩家 → Unified Agent → 单个 LLM
         ↓
    角色记忆缓存 (Gemini Context Caching)
    ├─ 爱丽丝: [缓存的角色设定 + 对话历史]
    ├─ 爱德华: [缓存的角色设定 + 对话历史]
    ├─ 管家:   [缓存的角色设定 + 对话历史]
    └─ 神父:   [缓存的角色设定 + 对话历史]
         ↓
    数据库持久化
```

**优势：**
- ✅ 成本降低 89%（使用 Context Caching）
- ✅ 架构简单，易于维护
- ✅ 灵活扩展，轻松添加新角色
- ✅ 统一管理，便于监控

#### 2.2.2 三层架构

1. **前端层** - React + Zustand 状态管理
2. **后端层** - FastAPI + LangChain AI 集成
3. **数据层** - PostgreSQL + AI 服务

#### 2.2.3 模块化设计

- **AI 服务模块** - 可切换不同 AI 提供商
- **游戏逻辑模块** - 独立的线索触发、幕转换逻辑
- **数据访问模块** - 统一的数据库访问接口

---


## 3. 核心设计理念

### 3.1 对话触发线索系统

#### 3.1.1 设计理念

**传统游戏：**
```
[按钮] 询问钥匙
[按钮] 询问不在场证明
[按钮] 询问关系
```

**我们的系统：**
```
玩家："请问您知道钥匙在哪里吗？"
系统：检测到关键词"钥匙" → 触发线索
NPC："其实...那天晚上我发现书房的钥匙不见了"
💡 获得新线索：失踪的书房钥匙
```

#### 3.1.2 触发机制

```python
# 对话触发器数据结构
{
    "trigger_keywords": ["钥匙", "书房钥匙", "钥匙不见"],
    "unlocked_clue_id": "clue_001",
    "character_id": 1,  # 特定角色触发，null 表示任意角色
    "act_number": 1,    # 特定幕触发
    "priority": 10      # 优先级
}
```

**触发流程：**
1. 玩家发送消息
2. 系统检查所有可用触发器
3. 匹配关键词（支持模糊匹配）
4. 触发优先级最高的线索
5. 更新玩家进度
6. 返回线索信息给前端

### 3.2 多幕剧情结构

#### 3.2.1 三幕式设计

```
第一幕：案发现场
  目标：初步调查，收集基础线索
  ├─ 了解案件背景
  ├─ 与主要角色见面
  ├─ 收集 3-5 个基础线索
  └─ 满足条件 → 自动进入第二幕

第二幕：深入调查
  目标：发现矛盾，揭露秘密
  ├─ 发现所有角色的秘密
  ├─ 找到矛盾证词
  ├─ 收集关键证据
  └─ 满足条件 → 自动进入第三幕

第三幕：真相揭露
  目标：指认凶手，还原真相
  ├─ 整理所有线索
  ├─ 推理案件真相
  └─ 指认凶手
```

#### 3.2.2 幕转换条件

```python
# 幕转换条件示例
{
    "from_act_number": 1,
    "to_act_number": 2,
    "conditions": {
        "clues_found": ["clue_001", "clue_002", "clue_003"],
        "min_characters_talked": 2,
        "min_dialogues": 5
    }
}
```

**转换流程：**
1. 每次对话后检查转换条件
2. 满足所有条件时触发转换
3. 更新玩家当前幕
4. 解锁新的场景和角色
5. 通知前端显示剧情转换

### 3.3 AI 角色一致性

#### 3.3.1 角色设定

每个角色包含：
- **基本信息** - 姓名、年龄、职业、性格
- **背景故事** - 详细的个人历史
- **角色秘密** - 隐藏的信息
- **说话风格** - 语气、常用语
- **案件相关** - 证词、可疑之处、是否凶手

#### 3.3.2 记忆管理

**Gemini Context Caching 方案：**
```
首次对话：
  创建角色缓存（800 tokens）
  包含：角色设定 + 角色扮演规则
  ↓
后续对话：
  使用缓存（0 tokens）
  只传递：当前幕 + 已发现线索 + 玩家问题
  ↓
自动对话历史：
  Gemini 自动管理对话历史
  角色记住所有之前的对话
```

**传统方案（备选）：**
```
每次对话：
  从数据库读取最近 10 条对话
  构建对话历史上下文
  传递给 AI
```

---


## 4. 技术栈

### 4.1 前端技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| **React** | 18.x | UI 框架 |
| **Zustand** | 4.x | 状态管理 |
| **React Query** | 5.x | 数据获取和缓存 |
| **React Router** | 6.x | 路由管理 |
| **TailwindCSS** | 3.x | 样式框架 |
| **Axios** | 1.x | HTTP 客户端 |

**选型理由：**
- React - 成熟的生态系统，组件化开发
- Zustand - 轻量级状态管理，比 Redux 简单
- React Query - 自动缓存和刷新，减少手动管理
- TailwindCSS - 快速开发，一致的设计系统

### 4.2 后端技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| **FastAPI** | 0.109.x | Web 框架 |
| **Uvicorn** | 0.27.x | ASGI 服务器 |
| **asyncpg** | 0.29.x | PostgreSQL 异步驱动 |
| **LangChain** | 0.1.x | AI 集成框架 |
| **Pydantic** | 2.5.x | 数据验证 |
| **python-dotenv** | 1.0.x | 环境变量管理 |

**选型理由：**
- FastAPI - 高性能，自动生成 API 文档
- asyncpg - 异步数据库访问，高并发性能
- LangChain - 统一的 AI 接口，支持多种模型

### 4.3 AI 服务

| 服务 | 用途 | 成本 |
|------|------|------|
| **Google Gemini** | 主要 AI 服务（推荐） | 低（支持 Caching） |
| **OpenAI GPT-4** | 备选方案 | 中 |
| **Anthropic Claude** | 备选方案 | 中 |
| **自定义模型** | 本地部署 | 无 |

**推荐配置：**
```bash
# 生产环境
AI_PROVIDER=gemini
USE_CONTEXT_CACHING=true
GEMINI_MODEL=gemini-1.5-pro-002

# 开发环境
AI_PROVIDER=gemini
USE_CONTEXT_CACHING=true
GEMINI_MODEL=gemini-1.5-flash-002
```

### 4.4 数据库

| 技术 | 版本 | 用途 |
|------|------|------|
| **PostgreSQL** | 15.x | 主数据库 |
| **JSONB** | - | 存储复杂数据结构 |

**选型理由：**
- PostgreSQL - 成熟稳定，支持 JSONB
- JSONB - 灵活存储角色设定、线索信息等

### 4.5 部署技术

| 技术 | 用途 |
|------|------|
| **Docker** | 容器化部署 |
| **Docker Compose** | 本地开发环境 |
| **Nginx** | 反向代理（可选） |

---


## 5. 数据库设计

### 5.1 核心表结构

#### 5.1.1 案件表 (cases)

```sql
CREATE TABLE cases (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,              -- 案件标题
    description TEXT NOT NULL,                -- 案件描述
    difficulty VARCHAR(20),                   -- 难度：简单/中等/困难
    case_type VARCHAR(50) NOT NULL,           -- 案件类型
    background TEXT NOT NULL,                 -- 案件背景
    truth JSONB NOT NULL,                     -- 真相信息
    timeline JSONB NOT NULL,                  -- 时间线
    evidence_chains JSONB NOT NULL,           -- 证据链
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);
```

**truth 字段结构：**
```json
{
    "killer_id": 3,
    "motive": "财产继承纠纷",
    "method": "毒药",
    "timeline": "晚上10点30分下毒",
    "key_evidence": ["clue_005", "clue_012"]
}
```

#### 5.1.2 角色表 (characters)

```sql
CREATE TABLE characters (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id),
    name VARCHAR(255) NOT NULL,               -- 角色姓名
    age INTEGER,                              -- 年龄
    occupation VARCHAR(255),                  -- 职业
    personality TEXT,                         -- 性格
    background JSONB NOT NULL,                -- 背景故事
    case_info JSONB NOT NULL,                 -- 案件相关信息
    dialogue_style JSONB NOT NULL,            -- 对话风格
    knowledge_graph JSONB NOT NULL,           -- 知识图谱
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**background 字段结构：**
```json
{
    "history": "曾是受害者的管家，服务了20年...",
    "secrets": [
        "知道主人的遗嘱内容",
        "与受害者女儿有秘密关系"
    ],
    "relationships": {
        "victim": "忠诚的仆人",
        "character_2": "竞争对手"
    }
}
```

**case_info 字段结构：**
```json
{
    "is_killer": false,
    "testimony": "案发时我在厨房准备晚餐...",
    "alibi": "厨师可以证明",
    "suspicious_points": [
        "证词中的时间有矛盾",
        "衣服上有不明污渍"
    ]
}
```

**dialogue_style 字段结构：**
```json
{
    "tone": "恭敬、谨慎",
    "example_phrases": [
        "是的，先生/女士",
        "容我想想...",
        "恕我直言"
    ],
    "emotional_range": ["平静", "紧张", "悲伤"]
}
```

#### 5.1.3 线索表 (clues)

```sql
CREATE TABLE clues (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id),
    clue_id VARCHAR(100) UNIQUE NOT NULL,     -- 线索ID
    clue_name VARCHAR(255) NOT NULL,          -- 线索名称
    clue_type VARCHAR(50),                    -- 类型：物证/证言/书面证据
    description TEXT NOT NULL,                -- 描述
    importance_level VARCHAR(20),             -- 重要性：关键/重要/一般
    related_characters INTEGER[],             -- 相关角色ID
    contradictions TEXT[],                    -- 矛盾点
    is_hidden BOOLEAN DEFAULT false,          -- 是否隐藏
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 5.1.4 幕表 (acts)

```sql
CREATE TABLE acts (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id),
    act_number INTEGER NOT NULL,              -- 幕序号
    act_name VARCHAR(255) NOT NULL,           -- 幕名称
    narrative_context TEXT NOT NULL,          -- 叙事背景
    available_clues VARCHAR(100)[],           -- 可用线索ID
    available_characters INTEGER[],           -- 可用角色ID
    available_scenes VARCHAR(100)[],          -- 可用场景ID
    objectives TEXT[],                        -- 目标
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 5.1.5 对话触发器表 (dialogue_triggers)

```sql
CREATE TABLE dialogue_triggers (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id),
    character_id INTEGER REFERENCES characters(id),  -- NULL表示任意角色
    act_number INTEGER NOT NULL,              -- 触发的幕
    trigger_keywords TEXT[] NOT NULL,         -- 触发关键词
    unlocked_clue_id VARCHAR(100),            -- 解锁的线索ID
    priority INTEGER DEFAULT 0,               -- 优先级
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 5.1.6 幕转换表 (act_transitions)

```sql
CREATE TABLE act_transitions (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id),
    from_act_number INTEGER NOT NULL,         -- 起始幕
    to_act_number INTEGER NOT NULL,           -- 目标幕
    conditions JSONB NOT NULL,                -- 转换条件
    narrative_text TEXT,                      -- 转换时的叙事文本
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**conditions 字段结构：**
```json
{
    "clues_found": ["clue_001", "clue_002", "clue_003"],
    "min_characters_talked": 2,
    "min_dialogues": 5
}
```

#### 5.1.7 玩家进度表 (player_progress)

```sql
CREATE TABLE player_progress (
    id SERIAL PRIMARY KEY,
    player_id VARCHAR(255) NOT NULL,          -- 玩家ID
    case_id INTEGER REFERENCES cases(id),
    current_act_number INTEGER DEFAULT 1,     -- 当前幕
    clues_discovered VARCHAR(100)[] DEFAULT '{}',  -- 已发现线索
    characters_met INTEGER[] DEFAULT '{}',    -- 已见过的角色
    current_scene VARCHAR(100),               -- 当前场景
    game_state VARCHAR(50) DEFAULT 'active',  -- 游戏状态
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 5.1.8 对话日志表 (dialogue_logs)

```sql
CREATE TABLE dialogue_logs (
    id SERIAL PRIMARY KEY,
    player_id VARCHAR(255) NOT NULL,
    case_id INTEGER REFERENCES cases(id),
    character_id INTEGER REFERENCES characters(id),
    player_message TEXT NOT NULL,             -- 玩家消息
    npc_response TEXT NOT NULL,               -- NPC回应
    clues_triggered VARCHAR(100)[],           -- 触发的线索
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 5.2 数据库关系图

```
cases (案件)
  ├─ characters (角色) [1:N]
  ├─ clues (线索) [1:N]
  ├─ acts (幕) [1:N]
  ├─ dialogue_triggers (对话触发器) [1:N]
  ├─ act_transitions (幕转换) [1:N]
  └─ player_progress (玩家进度) [1:N]

player_progress (玩家进度)
  └─ dialogue_logs (对话日志) [1:N]
```

### 5.3 索引设计

```sql
-- 性能优化索引
CREATE INDEX idx_characters_case_id ON characters(case_id);
CREATE INDEX idx_clues_case_id ON clues(case_id);
CREATE INDEX idx_clues_clue_id ON clues(clue_id);
CREATE INDEX idx_acts_case_id ON acts(case_id);
CREATE INDEX idx_dialogue_triggers_case_act ON dialogue_triggers(case_id, act_number);
CREATE INDEX idx_player_progress_player_case ON player_progress(player_id, case_id);
CREATE INDEX idx_dialogue_logs_player_case ON dialogue_logs(player_id, case_id);
```

---


## 6. 游戏流程设计

### 6.1 完整游戏流程

```
玩家进入游戏
    ↓
选择案件
    ↓
创建游戏会话
    ↓
┌─────────────────────────────────────────────────────────┐
│ 第一幕：案发现场                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1. 显示案件背景                                        │
│     "深夜，古老庄园传来一声惨叫..."                     │
│                                                         │
│  2. 玩家与角色对话                                      │
│     玩家："请问案发时你在哪里？"                        │
│     管家："我在厨房准备晚餐..."                         │
│     💡 触发线索：管家的证词                             │
│                                                         │
│  3. 收集基础线索                                        │
│     ✅ 管家的证词                                       │
│     ✅ 案发现场的泥土                                   │
│     ✅ 失踪的钥匙                                       │
│                                                         │
│  4. 满足转换条件                                        │
│     ✅ 收集3个线索                                      │
│     ✅ 与2个角色对话                                    │
│     → 自动进入第二幕                                    │
│                                                         │
└─────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────┐
│ 第二幕：深入调查                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1. 发现矛盾                                            │
│     管家说："我10点在厨房"                             │
│     厨师说："管家10点不在厨房"                         │
│     💡 触发线索：证词矛盾                               │
│                                                         │
│  2. 揭露秘密                                            │
│     玩家："你和受害者什么关系？"                        │
│     律师："其实...我是他的私生子"                       │
│     💡 触发线索：律师的秘密                             │
│                                                         │
│  3. 收集关键证据                                        │
│     ✅ 所有角色的秘密                                   │
│     ✅ 证词矛盾                                         │
│     ✅ 关键物证                                         │
│                                                         │
│  4. 满足转换条件                                        │
│     ✅ 收集8个线索                                      │
│     ✅ 与5个角色对话                                    │
│     → 自动进入第三幕                                    │
│                                                         │
└─────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────┐
│ 第三幕：真相揭露                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1. 整理线索                                            │
│     查看所有收集的线索                                  │
│     分析证据链                                          │
│                                                         │
│  2. 推理真相                                            │
│     谁是凶手？                                          │
│     作案动机？                                          │
│     作案手法？                                          │
│                                                         │
│  3. 指认凶手                                            │
│     选择嫌疑人                                          │
│     提供证据                                            │
│                                                         │
│  4. 结局                                                │
│     ✅ 正确：显示完整真相                               │
│     ❌ 错误：提示重新推理                               │
│                                                         │
└─────────────────────────────────────────────────────────┘
    ↓
游戏结束
```

### 6.2 对话流程详解

#### 6.2.1 玩家发送消息

```
前端 (ChatPanel.jsx)
    ↓
    用户输入："请问你知道钥匙在哪里吗？"
    ↓
    调用 API: POST /chat/message
    {
        "session_id": "12345",
        "message": "请问你知道钥匙在哪里吗？",
        "character_id": 1
    }
```

#### 6.2.2 后端处理

```
后端 (chat_routes.py)
    ↓
1. 获取玩家进度
   SELECT * FROM player_progress WHERE id = session_id
    ↓
2. 获取角色信息
   SELECT * FROM characters WHERE id = character_id
    ↓
3. 获取已发现线索
   SELECT * FROM clues WHERE clue_id = ANY(clues_discovered)
    ↓
4. 获取对话历史（最近10条）
   SELECT * FROM dialogue_logs 
   WHERE player_id = player_id AND character_id = character_id
   ORDER BY created_at DESC LIMIT 10
    ↓
5. 调用 AI 服务
   ai_service.generate_npc_response(
       character=角色信息,
       player_message="请问你知道钥匙在哪里吗？",
       context={当前幕, 案件标题},
       discovered_clues=[已发现线索列表],
       dialogue_history=[对话历史]
   )
    ↓
6. 检查线索触发
   SELECT * FROM dialogue_triggers
   WHERE act_number = current_act
   
   匹配关键词："钥匙" → 触发 clue_001
    ↓
7. 更新玩家进度
   UPDATE player_progress
   SET clues_discovered = clues_discovered || 'clue_001'
    ↓
8. 记录对话日志
   INSERT INTO dialogue_logs (...)
    ↓
9. 检查幕转换
   SELECT * FROM act_transitions
   WHERE from_act_number = current_act
   
   检查条件是否满足
    ↓
10. 返回响应
    {
        "response": "其实...那天晚上我发现钥匙不见了",
        "character_name": "管家",
        "emotion": "紧张",
        "new_clues": [{
            "clue_id": "clue_001",
            "name": "失踪的钥匙",
            "description": "书房的钥匙在案发当晚失踪"
        }],
        "act_changed": false
    }
```

#### 6.2.3 前端更新

```
前端接收响应
    ↓
1. 显示 NPC 回应
   ChatPanel: 显示对话气泡
    ↓
2. 更新线索面板
   CluePanel: 添加新线索，显示动画
    ↓
3. 更新状态
   Zustand Store: 更新 clues 列表
    ↓
4. 如果幕转换
   显示剧情转换动画
   更新当前幕信息
```

### 6.3 线索触发详细流程

```
玩家消息："请问你知道钥匙在哪里吗？"
    ↓
后端检查触发器
    ↓
┌─────────────────────────────────────────────────────────┐
│ 可用触发器列表                                           │
├─────────────────────────────────────────────────────────┤
│ 1. 触发器 A                                             │
│    关键词: ["钥匙", "书房钥匙"]                         │
│    解锁线索: clue_001                                   │
│    优先级: 10                                           │
│    ✅ 匹配成功！                                        │
│                                                         │
│ 2. 触发器 B                                             │
│    关键词: ["遗嘱", "继承"]                             │
│    解锁线索: clue_002                                   │
│    优先级: 5                                            │
│    ❌ 不匹配                                            │
└─────────────────────────────────────────────────────────┘
    ↓
选择优先级最高的触发器 A
    ↓
解锁线索 clue_001
    ↓
更新玩家进度
    ↓
返回新线索信息
```

### 6.4 幕转换详细流程

```
每次对话后检查
    ↓
获取当前幕的转换条件
    ↓
┌─────────────────────────────────────────────────────────┐
│ 第一幕 → 第二幕 转换条件                                 │
├─────────────────────────────────────────────────────────┤
│ ✅ 收集线索: ["clue_001", "clue_002", "clue_003"]      │
│    玩家已收集: ["clue_001", "clue_002", "clue_003"]    │
│                                                         │
│ ✅ 对话角色数: >= 2                                     │
│    玩家已对话: [1, 2, 3] (3个角色)                     │
│                                                         │
│ ✅ 对话次数: >= 5                                       │
│    玩家对话次数: 8 次                                   │
└─────────────────────────────────────────────────────────┘
    ↓
所有条件满足！
    ↓
更新玩家进度
UPDATE player_progress SET current_act_number = 2
    ↓
返回转换信息
{
    "act_changed": true,
    "new_act": {
        "act_number": 2,
        "act_name": "第二幕：深入调查",
        "narrative_context": "随着调查深入，你发现事情并不简单..."
    }
}
    ↓
前端显示剧情转换
```

---


## 7. AI 集成方案

### 7.1 AI 服务架构

#### 7.1.1 双服务架构

```python
# 服务选择逻辑
USE_CONTEXT_CACHING = os.getenv("USE_CONTEXT_CACHING", "false").lower() == "true"

if USE_CONTEXT_CACHING:
    # 使用 Gemini Context Caching（推荐）
    from gemini_cache_service import get_gemini_cache_service
    active_ai_service = get_gemini_cache_service()
else:
    # 使用传统 AI 服务
    from ai_service import ai_service
    active_ai_service = ai_service
```

### 7.2 Gemini Context Caching 方案（推荐）

#### 7.2.1 工作原理

```
首次对话（创建缓存）
玩家 → 爱丽丝
    ↓
创建爱丽丝的缓存（800 tokens）
包含：
  - 角色基本信息
  - 角色背景故事
  - 说话风格
  - 角色秘密
  - 案件相关信息
  - 角色扮演规则
    ↓
发送消息（10 tokens）
包含：
  - 当前幕信息
  - 已发现线索
  - 玩家问题
    ↓
总计：810 tokens

后续对话（使用缓存）
玩家 → 爱丽丝
    ↓
使用现有缓存（0 tokens）✅
    ↓
发送消息（10 tokens）
    ↓
总计：10 tokens（节省 98.8%！）
```

#### 7.2.2 缓存内容

**静态内容（缓存）：**
```python
system_instruction = f"""
# 角色扮演指令

你正在扮演侦探游戏《{case_title}》中的角色：**{character_name}**

## 基本信息
- 姓名：{name}
- 职业：{occupation}
- 年龄：{age}
- 性格：{personality}

## 角色背景
{background_history}

## 说话风格
- 语气：{tone}
- 常用语：{example_phrases}

## 角色秘密
{secrets}

## 案件相关
{'⚠️ 你是凶手！' if is_killer else '你不是凶手'}

### 你的证词
{testimony}

### 可疑之处
{suspicious_points}

## 角色扮演规则
1. 保持角色一致性，记住之前说过的话
2. 根据对话历史，回答要有连贯性
3. 如果玩家重复问题，要表现出不耐烦
4. 用第一人称回答，展现情感和细节
5. 回答长度50-150字
6. 如果是凶手，要撒谎但留破绽

现在，请进入角色，准备回答玩家的问题。
"""
```

**动态内容（每次传递）：**
```python
context_info = f"""
---
**当前场景**
- 幕：{act_name}
- 剧情：{narrative_context}
- 玩家已发现的线索：{discovered_clues}
---

**玩家问**：{player_message}
"""
```

#### 7.2.3 成本对比

**场景：10 个角色，每个 10 次对话**

| 方案 | Token 用量 | 成本 | 节省 |
|------|-----------|------|------|
| 传统方式 | 81,000 | $10.13 | - |
| Gemini Caching | 9,000 | $1.13 | **$9.00 (89%)** |

**月成本（1,000 个玩家）：**

| 方案 | 月成本 | 年成本 |
|------|--------|--------|
| 传统方式 | $10,125 | $121,500 |
| Gemini Caching | $1,125 | $13,500 |
| **节省** | **$9,000/月** | **$108,000/年** |

### 7.3 传统 AI 服务方案

#### 7.3.1 工作原理

```python
async def generate_npc_response(
    character: Dict,
    player_message: str,
    context: Dict,
    discovered_clues: List[str],
    dialogue_history: List[Dict] = None
) -> Dict:
    # 构建 System Prompt
    system_prompt = f"""
    你正在扮演：{character['name']}
    ...（完整角色信息）
    
    已发现线索：{discovered_clues}
    
    对话历史：
    {format_dialogue_history(dialogue_history)}
    """
    
    # 调用 LLM
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=player_message)
    ]
    
    response = await llm.ainvoke(messages)
    return {"response": response.content}
```

#### 7.3.2 对话历史管理

```python
# 获取最近 10 条对话
dialogue_history = await conn.fetch("""
    SELECT 
        c.name as character_name,
        dl.player_message,
        dl.npc_response,
        dl.created_at
    FROM dialogue_logs dl
    LEFT JOIN characters c ON c.id = dl.character_id
    WHERE dl.player_id = $1 AND dl.case_id = $2
    ORDER BY dl.created_at DESC
    LIMIT 10
""", player_id, case_id)

# 反转顺序（从旧到新）
dialogue_history = list(reversed(dialogue_history))
```

### 7.4 AI 提供商支持

#### 7.4.1 支持的 AI 服务

| 提供商 | 模型 | 配置 |
|--------|------|------|
| **Google Gemini** | gemini-1.5-pro-002 | 推荐，支持 Caching |
| **OpenAI** | gpt-4, gpt-3.5-turbo | 通用方案 |
| **Anthropic** | claude-3-opus | 高质量方案 |
| **自定义** | 任何 OpenAI 兼容 API | 灵活方案 |

#### 7.4.2 配置示例

**Gemini（推荐）：**
```bash
# backend/.env
GOOGLE_API_KEY=your_google_api_key
USE_CONTEXT_CACHING=true
GEMINI_MODEL=gemini-1.5-pro-002
CACHE_TTL_MINUTES=60
```

**OpenAI：**
```bash
# backend/.env
AI_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4
USE_CONTEXT_CACHING=false
```

**自定义模型（如 DeepSeek）：**
```bash
# backend/.env
AI_PROVIDER=openai
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
USE_CONTEXT_CACHING=false
```

### 7.5 AI 响应处理

#### 7.5.1 响应格式

```python
{
    "response": "其实...那天晚上我发现钥匙不见了",
    "emotion": "紧张",
    "should_trigger_clue": None
}
```

#### 7.5.2 错误处理

```python
try:
    response = await llm.ainvoke(messages)
    content = response.content.strip()
except Exception as e:
    # 降级到默认回应
    content = f"（{character['name']}沉默地看着你，似乎在思考如何回答）"
    content += "抱歉，我现在不太方便回答这个问题。"
```

---


## 8. 前端设计

### 8.1 页面结构

```
App
├── HomePage (首页)
│   ├── 案件列表
│   └── 开始游戏按钮
│
└── GamePage (游戏页面)
    ├── 顶部信息栏
    │   ├── 案件标题
    │   ├── 当前幕
    │   └── 统计信息（线索数、对话数）
    │
    ├── 主内容区
    │   ├── ChatPanel (对话面板) - 默认显示
    │   ├── CluePanel (线索面板)
    │   ├── CharacterPanel (角色面板)
    │   └── ScenePanel (场景面板)
    │
    └── 底部标签栏
        ├── 对话
        ├── 线索
        ├── 角色
        └── 场景
```

### 8.2 核心组件

#### 8.2.1 ChatPanel (对话面板)

**功能：**
- 显示对话历史
- 发送消息
- 选择对话角色
- 显示新线索提示

**状态管理：**
```javascript
const [messages, setMessages] = useState([]);
const [selectedCharacter, setSelectedCharacter] = useState(null);
const [inputMessage, setInputMessage] = useState('');
```

**关键代码：**
```javascript
const sendMessage = useMutation({
  mutationFn: (data) => gameApi.sendMessage(data),
  onSuccess: (response) => {
    // 添加消息到历史
    addMessage({
      type: 'player',
      content: inputMessage
    });
    addMessage({
      type: 'npc',
      character: response.character_name,
      content: response.response,
      emotion: response.emotion
    });
    
    // 如果有新线索
    if (response.new_clues.length > 0) {
      response.new_clues.forEach(clue => {
        addClue(clue);
        showClueNotification(clue);
      });
    }
    
    // 如果幕转换
    if (response.act_changed) {
      showActTransition(response.new_act);
    }
  }
});
```

#### 8.2.2 CluePanel (线索面板)

**功能：**
- 显示已收集线索
- 线索分类（物证、证言、书面证据）
- 线索详情查看
- 线索关联显示

**UI 设计：**
```
┌─────────────────────────────────────┐
│ 线索面板                             │
├─────────────────────────────────────┤
│                                     │
│ 📋 物证 (3)                         │
│ ┌─────────────────────────────────┐ │
│ │ 💡 失踪的钥匙                    │ │
│ │ 书房的钥匙在案发当晚失踪         │ │
│ │ 重要性：⭐⭐⭐                   │ │
│ └─────────────────────────────────┘ │
│                                     │
│ 💬 证言 (2)                         │
│ ┌─────────────────────────────────┐ │
│ │ 💡 管家的证词                    │ │
│ │ 管家声称案发时在厨房             │ │
│ │ 重要性：⭐⭐                     │ │
│ └─────────────────────────────────┘ │
│                                     │
└─────────────────────────────────────┘
```

#### 8.2.3 CharacterPanel (角色面板)

**功能：**
- 显示所有角色
- 角色基本信息
- 对话状态（已对话/未对话）
- 快速切换对话对象

**UI 设计：**
```
┌─────────────────────────────────────┐
│ 角色面板                             │
├─────────────────────────────────────┤
│                                     │
│ 👤 爱丽丝 (管家)                    │
│    年龄：45岁                       │
│    状态：✅ 已对话 (3次)            │
│    [开始对话]                       │
│                                     │
│ 👤 爱德华 (律师)                    │
│    年龄：38岁                       │
│    状态：✅ 已对话 (1次)            │
│    [开始对话]                       │
│                                     │
│ 👤 神父                             │
│    年龄：60岁                       │
│    状态：❌ 未对话                  │
│    [开始对话]                       │
│                                     │
└─────────────────────────────────────┘
```

### 8.3 状态管理 (Zustand)

```javascript
// store/gameStore.js
export const useGameStore = create((set) => ({
  // 游戏状态
  caseId: null,
  currentAct: 1,
  
  // 数据
  clues: [],
  characters: [],
  scenes: [],
  messages: [],
  
  // Actions
  setCurrentAct: (act) => set({ currentAct: act }),
  
  addClue: (clue) => set((state) => ({
    clues: [...state.clues, clue]
  })),
  
  addMessage: (message) => set((state) => ({
    messages: [...state.messages, message]
  })),
  
  setClues: (clues) => set({ clues }),
  setCharacters: (characters) => set({ characters }),
  setScenes: (scenes) => set({ scenes }),
}));
```

### 8.4 数据获取 (React Query)

```javascript
// 获取游戏进度
const { data: progress } = useQuery({
  queryKey: ['progress', sessionId],
  queryFn: () => gameApi.getProgress(sessionId),
  refetchInterval: 5000, // 每5秒刷新
});

// 获取线索
const { data: clues } = useQuery({
  queryKey: ['clues', sessionId],
  queryFn: () => gameApi.getClues(sessionId),
  refetchInterval: 5000,
});

// 发送消息
const sendMessage = useMutation({
  mutationFn: (data) => gameApi.sendMessage(data),
  onSuccess: (response) => {
    // 处理响应
  }
});
```

---

## 9. 后端 API 设计

### 9.1 API 端点列表

#### 9.1.1 游戏管理

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/game/start` | 开始新游戏 |
| GET | `/game/progress/{session_id}` | 获取游戏进度 |
| GET | `/game/cases` | 获取案件列表 |
| GET | `/game/cases/{case_id}` | 获取案件详情 |

#### 9.1.2 对话系统

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/chat/message` | 发送聊天消息 |
| GET | `/chat/hint/{session_id}` | 获取提示 |

#### 9.1.3 数据查询

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | `/data/clues/{session_id}` | 获取已发现线索 |
| GET | `/data/characters/{case_id}/{act}` | 获取角色列表 |
| GET | `/data/scenes/{case_id}/{act}` | 获取场景列表 |

### 9.2 API 详细设计

#### 9.2.1 开始游戏

**请求：**
```http
POST /game/start
Content-Type: application/json

{
    "player_id": "player_001",
    "case_id": 1
}
```

**响应：**
```json
{
    "session_id": "12345",
    "case_title": "神秘庄园谋杀案",
    "current_act": 1,
    "act_name": "第一幕：案发现场",
    "narrative": "深夜，古老庄园传来一声惨叫..."
}
```

#### 9.2.2 发送消息

**请求：**
```http
POST /chat/message
Content-Type: application/json

{
    "session_id": "12345",
    "message": "请问你知道钥匙在哪里吗？",
    "character_id": 1
}
```

**响应：**
```json
{
    "response": "其实...那天晚上我发现钥匙不见了",
    "character_name": "管家",
    "emotion": "紧张",
    "new_clues": [
        {
            "clue_id": "clue_001",
            "name": "失踪的钥匙",
            "description": "书房的钥匙在案发当晚失踪",
            "clue_type": "物证",
            "importance": "关键"
        }
    ],
    "act_changed": false,
    "new_act": null
}
```

#### 9.2.3 获取线索

**请求：**
```http
GET /data/clues/12345
```

**响应：**
```json
[
    {
        "clue_id": "clue_001",
        "name": "失踪的钥匙",
        "description": "书房的钥匙在案发当晚失踪",
        "clue_type": "物证",
        "importance": "关键",
        "related_characters": [1, 3]
    },
    {
        "clue_id": "clue_002",
        "name": "管家的证词",
        "description": "管家声称案发时在厨房",
        "clue_type": "证言",
        "importance": "重要",
        "related_characters": [1]
    }
]
```

### 9.3 错误处理

```python
# 统一错误响应格式
{
    "error": "error_code",
    "message": "错误描述",
    "details": {}
}

# 常见错误码
- session_not_found: 会话不存在
- character_not_found: 角色不存在
- invalid_request: 无效请求
- ai_service_error: AI服务错误
```

---


## 10. 核心功能实现

### 10.1 线索触发系统

#### 10.1.1 关键词匹配算法

```python
async def check_dialogue_triggers(
    player_message: str,
    triggers: List[Dict],
    discovered_clues: List[str]
) -> Optional[str]:
    """检查对话是否触发线索"""
    
    # 过滤掉已发现的线索
    available_triggers = [
        t for t in triggers 
        if t.get('unlocked_clue_id') not in discovered_clues
    ]
    
    if not available_triggers:
        return None
    
    # 按优先级排序
    sorted_triggers = sorted(
        available_triggers, 
        key=lambda x: x.get('priority', 0), 
        reverse=True
    )
    
    # 关键词匹配
    message_lower = player_message.lower()
    for trigger in sorted_triggers:
        keywords = trigger.get('trigger_keywords', [])
        for keyword in keywords:
            if keyword.lower() in message_lower:
                return trigger.get('unlocked_clue_id')
    
    return None
```

#### 10.1.2 触发器优先级

```
优先级规则：
- 10: 关键线索（必须触发）
- 5:  重要线索（推荐触发）
- 1:  一般线索（可选触发）

示例：
玩家："请问钥匙和遗嘱的事情"

触发器 A: 关键词["钥匙"], 优先级10
触发器 B: 关键词["遗嘱"], 优先级5

→ 触发器 A 优先触发
```

### 10.2 幕转换系统

#### 10.2.1 条件检查

```python
async def check_act_transition(
    conn, 
    session_id: int, 
    progress: Dict
) -> bool:
    """检查是否满足幕转换条件"""
    
    # 获取转换条件
    transition = await conn.fetchrow("""
        SELECT * FROM act_transitions
        WHERE case_id = $1 AND from_act_number = $2
    """, progress['case_id'], progress['current_act_number'])
    
    if not transition:
        return False
    
    conditions = transition['conditions']
    
    # 检查线索条件
    if 'clues_found' in conditions:
        required_clues = conditions['clues_found']
        discovered = progress['clues_discovered']
        if not all(clue_id in discovered for clue_id in required_clues):
            return False
    
    # 检查对话条件
    if 'min_characters_talked' in conditions:
        min_count = conditions['min_characters_talked']
        if len(progress['characters_met']) < min_count:
            return False
    
    # 检查对话次数
    if 'min_dialogues' in conditions:
        dialogue_count = await conn.fetchval("""
            SELECT COUNT(*) FROM dialogue_logs
            WHERE player_id = $1 AND case_id = $2
        """, progress['player_id'], progress['case_id'])
        
        if dialogue_count < conditions['min_dialogues']:
            return False
    
    return True
```

#### 10.2.2 转换执行

```python
if act_changed:
    # 获取新幕信息
    new_act = await conn.fetchrow("""
        SELECT * FROM acts 
        WHERE case_id = $1 AND act_number = $2
    """, progress['case_id'], progress['current_act_number'] + 1)
    
    if new_act:
        # 更新玩家进度
        await conn.execute("""
            UPDATE player_progress
            SET current_act_number = $1, updated_at = NOW()
            WHERE id = $2
        """, new_act['act_number'], session_id)
        
        # 返回转换信息
        response_data["act_changed"] = True
        response_data["new_act"] = {
            "act_number": new_act['act_number'],
            "act_name": new_act['act_name'],
            "narrative_context": new_act['narrative_context']
        }
```

### 10.3 对话历史管理

#### 10.3.1 历史记录

```python
# 记录对话
await conn.execute("""
    INSERT INTO dialogue_logs (
        player_id, 
        case_id, 
        character_id, 
        player_message, 
        npc_response,
        clues_triggered
    )
    VALUES ($1, $2, $3, $4, $5, $6)
""", 
    progress['player_id'], 
    progress['case_id'], 
    character_id, 
    player_message, 
    npc_response,
    triggered_clues
)
```

#### 10.3.2 历史查询

```python
# 获取对话历史（最近10条）
dialogue_history = await conn.fetch("""
    SELECT 
        c.name as character_name,
        dl.player_message,
        dl.npc_response,
        dl.created_at
    FROM dialogue_logs dl
    LEFT JOIN characters c ON c.id = dl.character_id
    WHERE dl.player_id = $1 
      AND dl.case_id = $2
      AND dl.character_id = $3
    ORDER BY dl.created_at DESC
    LIMIT 10
""", player_id, case_id, character_id)

# 反转顺序（从旧到新）
dialogue_history = list(reversed(dialogue_history))
```

### 10.4 AI 响应生成

#### 10.4.1 System Prompt 构建

```python
def build_system_prompt(
    character: Dict,
    context: Dict,
    discovered_clues: List[str],
    dialogue_history: List[Dict]
) -> str:
    """构建 System Prompt"""
    
    # 角色信息
    character_info = f"""
你正在扮演侦探游戏中的角色：{character['name']}

基本信息：
- 职业：{character.get('occupation', '未知')}
- 年龄：{character.get('age', '未知')}
- 性格：{character.get('personality', '普通')}
- 背景：{character['background']['history']}
"""
    
    # 案件相关
    case_info = f"""
{'⚠️ 你是凶手！回答时要隐瞒真相，但可以留下破绽。' 
 if character['case_info']['is_killer'] else ''}

你的证词：{character['case_info']['testimony']}
"""
    
    # 当前场景
    scene_info = f"""
当前场景：
- 幕：{context['act_name']}
- 剧情：{context.get('narrative_context', '')}
- 玩家已发现的线索：{', '.join(discovered_clues[:5])}
"""
    
    # 对话历史
    history_info = ""
    if dialogue_history:
        history_lines = []
        for h in dialogue_history[-3:]:  # 最近3轮
            history_lines.append(f"玩家：{h['player_message']}")
            history_lines.append(f"你：{h['npc_response']}")
        history_info = "\n\n对话历史：\n" + "\n".join(history_lines)
    
    # 角色扮演规则
    rules = """
角色扮演要求：
1. 保持角色一致性，记住之前说过的话
2. 根据对话历史，回答要有连贯性
3. 如果玩家重复问题，要表现出不耐烦
4. 用第一人称回答，展现情感和细节
5. 回答长度50-150字
"""
    
    return character_info + case_info + scene_info + history_info + rules
```

#### 10.4.2 LLM 调用

```python
async def generate_npc_response(
    character: Dict,
    player_message: str,
    context: Dict,
    discovered_clues: List[str],
    dialogue_history: List[Dict] = None
) -> Dict:
    """生成 NPC 回应"""
    
    # 构建 System Prompt
    system_prompt = build_system_prompt(
        character, context, discovered_clues, dialogue_history
    )
    
    # 调用 LLM
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"玩家问：{player_message}")
    ]
    
    try:
        response = await llm.ainvoke(messages)
        content = response.content.strip()
    except Exception as e:
        # 降级处理
        content = f"（{character['name']}沉默地看着你）"
        content += "抱歉，我现在不太方便回答。"
    
    return {
        "response": content,
        "emotion": "平静",
        "should_trigger_clue": None
    }
```

---

## 11. 成本优化方案

### 11.1 Gemini Context Caching

#### 11.1.1 成本对比

**传统方式（每次发送完整 Prompt）：**
```
每次对话：
  System Prompt: 800 tokens
  用户消息: 10 tokens
  总计: 810 tokens

100 次对话：
  100 × 810 = 81,000 tokens
  成本: $10.13
```

**Gemini Caching（缓存 System Prompt）：**
```
首次对话：
  创建缓存: 800 tokens
  用户消息: 10 tokens
  总计: 810 tokens

后续 99 次对话：
  使用缓存: 0 tokens
  用户消息: 10 tokens
  总计: 10 tokens × 99 = 990 tokens

总计：
  810 + 990 = 1,800 tokens
  成本: $0.23
  节省: 97.7%！
```

#### 11.1.2 实际场景成本

**场景：10 个角色，每个 10 次对话**

| 方案 | 首次对话 | 后续对话 | 总 Token | 成本 | 节省 |
|------|---------|---------|---------|------|------|
| 传统 | 810×10 | 810×90 | 81,000 | $10.13 | - |
| Caching | 810×10 | 10×90 | 9,000 | $1.13 | 89% |

**月成本（1,000 玩家）：**

| 方案 | 月 Token | 月成本 | 年成本 |
|------|---------|--------|--------|
| 传统 | 81,000,000 | $10,125 | $121,500 |
| Caching | 9,000,000 | $1,125 | $13,500 |
| **节省** | - | **$9,000** | **$108,000** |

### 11.2 其他优化策略

#### 11.2.1 对话历史限制

```python
# 只保留最近 10 条对话
dialogue_history = dialogue_history[-10:]
```

#### 11.2.2 线索信息精简

```python
# 只传递线索名称，不传递完整描述
clue_names = [clue['name'] for clue in discovered_clues]
```

#### 11.2.3 批量处理

```python
# 批量获取数据，减少数据库查询
async with conn.transaction():
    character = await conn.fetchrow(...)
    clues = await conn.fetch(...)
    history = await conn.fetch(...)
```

---


## 12. 部署方案

### 12.1 本地开发环境

#### 12.1.1 环境要求

- **Node.js** >= 16.x
- **Python** >= 3.8
- **PostgreSQL** >= 15.x
- **Git**

#### 12.1.2 快速启动

```bash
# 1. 克隆项目
git clone <repository-url>
cd ai-detective-game

# 2. 创建数据库
psql -U postgres -c "CREATE DATABASE detective_game"
psql -U postgres -d detective_game -f database/schema.sql
psql -U postgres -d detective_game -f database/example_act_system.sql

# 3. 配置后端
cd backend
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 配置数据库和 AI API

# 4. 启动后端
python main.py

# 5. 配置前端（新终端）
cd frontend
npm install

# 6. 启动前端
npm start

# 访问 http://localhost:3000
```

#### 12.1.3 Windows 快速启动

```bash
# 一键启动所有服务
start_all.bat

# 或分别启动
start_backend.bat
start_frontend.bat

# 停止所有服务
stop_all.bat
```

### 12.2 Docker 部署

#### 12.2.1 Docker Compose 配置

```yaml
# docker-compose.yml
version: '3.8'

services:
  # PostgreSQL 数据库
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: detective_game
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5433:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database:/docker-entrypoint-initdb.d
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # 后端服务
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DB_HOST: postgres
      DB_PORT: 5432
      DB_USER: postgres
      DB_PASSWORD: postgres
      DB_NAME: detective_game
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./backend:/app

  # 前端服务
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
    volumes:
      - ./frontend:/app
      - /app/node_modules

volumes:
  postgres_data:
```

#### 12.2.2 启动命令

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down

# 重建服务
docker-compose up -d --build
```

### 12.3 生产环境部署

#### 12.3.1 架构图

```
Internet
    ↓
Nginx (反向代理 + SSL)
    ↓
┌─────────────────────────────────────┐
│  Docker Compose                     │
│  ┌──────────┐  ┌──────────┐        │
│  │ Frontend │  │ Backend  │        │
│  │ (React)  │  │ (FastAPI)│        │
│  └──────────┘  └──────────┘        │
│       │              │              │
│       └──────┬───────┘              │
│              │                      │
│       ┌──────────────┐              │
│       │  PostgreSQL  │              │
│       └──────────────┘              │
└─────────────────────────────────────┘
```

#### 12.3.2 Nginx 配置

```nginx
# /etc/nginx/sites-available/detective-game
server {
    listen 80;
    server_name your-domain.com;
    
    # 前端
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
    
    # 后端 API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

#### 12.3.3 SSL 配置（Let's Encrypt）

```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo certbot renew --dry-run
```

### 12.4 环境变量配置

#### 12.4.1 后端环境变量

```bash
# backend/.env

# 数据库配置
DB_HOST=localhost
DB_PORT=5433
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=detective_game

# AI 服务配置
AI_PROVIDER=gemini
GOOGLE_API_KEY=your_google_api_key

# Gemini Context Caching
USE_CONTEXT_CACHING=true
CACHE_TTL_MINUTES=60
GEMINI_MODEL=gemini-1.5-pro-002

# 服务器配置
HOST=0.0.0.0
PORT=8000
```

#### 12.4.2 前端环境变量

```bash
# frontend/.env

# API 地址
REACT_APP_API_URL=http://localhost:8000

# 生产环境
# REACT_APP_API_URL=https://your-domain.com/api
```

---

## 13. 扩展性设计

### 13.1 添加新案件

#### 13.1.1 案件数据结构

```json
{
    "title": "新案件标题",
    "description": "案件描述",
    "difficulty": "中等",
    "background": "案件背景故事...",
    "truth": {
        "killer_id": 3,
        "motive": "动机",
        "method": "手法"
    },
    "characters": [...],
    "clues": [...],
    "acts": [...],
    "dialogue_triggers": [...],
    "act_transitions": [...]
}
```

#### 13.1.2 导入工具

```bash
# 使用导入工具
python tools/import_to_database.py data/new_case.json

# 或使用快速导入
python quick_import.py
```

### 13.2 添加新 AI 提供商

#### 13.2.1 实现 AI 服务接口

```python
# backend/custom_ai_service.py

class CustomAIService:
    def __init__(self):
        self.api_key = os.getenv("CUSTOM_API_KEY")
        self.base_url = os.getenv("CUSTOM_BASE_URL")
    
    async def generate_npc_response(
        self,
        character: Dict,
        player_message: str,
        context: Dict,
        discovered_clues: List[str],
        dialogue_history: List[Dict] = None
    ) -> Dict:
        """生成 NPC 回应"""
        # 实现你的 AI 调用逻辑
        pass
    
    async def check_dialogue_triggers(
        self,
        player_message: str,
        triggers: List[Dict],
        discovered_clues: List[str]
    ) -> Optional[str]:
        """检查对话触发"""
        # 实现触发检查逻辑
        pass
```

#### 13.2.2 注册服务

```python
# backend/chat_routes.py

# 添加新的服务选项
if AI_PROVIDER == "custom":
    from custom_ai_service import CustomAIService
    active_ai_service = CustomAIService()
```

### 13.3 添加新功能模块

#### 13.3.1 模块化设计

```
backend/
├── ai_service.py           # AI 服务
├── gemini_cache_service.py # Gemini Caching
├── game_logic.py           # 游戏逻辑（新增）
├── clue_system.py          # 线索系统（新增）
└── act_system.py           # 幕系统（新增）
```

#### 13.3.2 示例：添加成就系统

```python
# backend/achievement_system.py

class AchievementSystem:
    async def check_achievements(
        self, 
        player_id: str, 
        progress: Dict
    ) -> List[Dict]:
        """检查玩家成就"""
        achievements = []
        
        # 检查线索收集成就
        if len(progress['clues_discovered']) >= 10:
            achievements.append({
                "id": "clue_collector",
                "name": "线索收集家",
                "description": "收集10个线索"
            })
        
        return achievements
```

---

## 14. 性能优化

### 14.1 数据库优化

#### 14.1.1 索引优化

```sql
-- 常用查询索引
CREATE INDEX idx_player_progress_lookup 
ON player_progress(player_id, case_id);

CREATE INDEX idx_dialogue_logs_recent 
ON dialogue_logs(player_id, case_id, created_at DESC);

CREATE INDEX idx_clues_case_lookup 
ON clues(case_id, clue_id);
```

#### 14.1.2 查询优化

```python
# 使用连接池
db_pool = await asyncpg.create_pool(
    host=DB_HOST,
    port=DB_PORT,
    user=DB_USER,
    password=DB_PASSWORD,
    database=DB_NAME,
    min_size=10,
    max_size=20
)

# 批量查询
async with db_pool.acquire() as conn:
    async with conn.transaction():
        progress = await conn.fetchrow(...)
        character = await conn.fetchrow(...)
        clues = await conn.fetch(...)
```

### 14.2 缓存策略

#### 14.2.1 前端缓存

```javascript
// React Query 缓存配置
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5000,      // 5秒内数据视为新鲜
      cacheTime: 300000,    // 5分钟缓存时间
      refetchOnWindowFocus: false,
    },
  },
});
```

#### 14.2.2 后端缓存

```python
# 案件数据缓存（不常变化）
case_cache = {}

async def get_case(case_id: int):
    if case_id in case_cache:
        return case_cache[case_id]
    
    case = await conn.fetchrow(...)
    case_cache[case_id] = case
    return case
```

### 14.3 AI 调用优化

#### 14.3.1 使用 Context Caching

```python
# 启用 Gemini Context Caching
USE_CONTEXT_CACHING=true

# 节省 89% Token 成本
# 提升响应速度
```

#### 14.3.2 并发控制

```python
# 限制并发 AI 请求
semaphore = asyncio.Semaphore(10)

async def generate_response(...):
    async with semaphore:
        response = await ai_service.generate_npc_response(...)
        return response
```

---


## 15. 安全性设计

### 15.1 API 安全

#### 15.1.1 请求验证

```python
from pydantic import BaseModel, validator

class ChatRequest(BaseModel):
    session_id: str
    message: str
    character_id: Optional[int] = None
    
    @validator('message')
    def message_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('消息不能为空')
        if len(v) > 1000:
            raise ValueError('消息过长')
        return v
```

#### 15.1.2 SQL 注入防护

```python
# 使用参数化查询
await conn.fetchrow("""
    SELECT * FROM player_progress 
    WHERE id = $1
""", session_id)  # ✅ 安全

# 避免字符串拼接
# query = f"SELECT * FROM player_progress WHERE id = {session_id}"  # ❌ 危险
```

#### 15.1.3 CORS 配置

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # 生产环境改为实际域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 15.2 数据安全

#### 15.2.1 敏感信息保护

```python
# 环境变量存储敏感信息
GOOGLE_API_KEY=your_api_key  # ✅ 安全

# 不要硬编码
# api_key = "sk-xxx"  # ❌ 危险
```

#### 15.2.2 数据库连接安全

```python
# 使用环境变量
DB_PASSWORD = os.getenv("DB_PASSWORD")

# 使用 SSL 连接（生产环境）
db_pool = await asyncpg.create_pool(
    ...,
    ssl='require'
)
```

### 15.3 用户输入过滤

#### 15.3.1 XSS 防护

```javascript
// 前端：使用 React 自动转义
<div>{userMessage}</div>  // ✅ 安全

// 避免 dangerouslySetInnerHTML
// <div dangerouslySetInnerHTML={{__html: userMessage}} />  // ❌ 危险
```

#### 15.3.2 内容过滤

```python
def sanitize_message(message: str) -> str:
    """清理用户输入"""
    # 移除特殊字符
    message = re.sub(r'[<>]', '', message)
    # 限制长度
    message = message[:1000]
    return message.strip()
```

---

## 16. 监控和日志

### 16.1 日志系统

#### 16.1.1 日志配置

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

#### 16.1.2 关键事件日志

```python
# 游戏开始
logger.info(f"Game started: player={player_id}, case={case_id}")

# 线索触发
logger.info(f"Clue triggered: player={player_id}, clue={clue_id}")

# 幕转换
logger.info(f"Act changed: player={player_id}, from={from_act}, to={to_act}")

# AI 调用
logger.info(f"AI request: character={character_id}, tokens={token_count}")

# 错误
logger.error(f"Error: {error_message}", exc_info=True)
```

### 16.2 性能监控

#### 16.2.1 响应时间监控

```python
import time

async def send_message(...):
    start_time = time.time()
    
    # 处理请求
    response = await process_message(...)
    
    duration = time.time() - start_time
    logger.info(f"Request duration: {duration:.2f}s")
    
    return response
```

#### 16.2.2 Token 使用监控

```python
class TokenMonitor:
    def __init__(self):
        self.total_tokens = 0
        self.request_count = 0
    
    def record(self, tokens: int):
        self.total_tokens += tokens
        self.request_count += 1
    
    def get_stats(self):
        avg_tokens = self.total_tokens / self.request_count if self.request_count > 0 else 0
        return {
            "total_tokens": self.total_tokens,
            "request_count": self.request_count,
            "avg_tokens": avg_tokens
        }
```

---

## 17. 测试策略

### 17.1 单元测试

#### 17.1.1 后端测试

```python
# tests/test_clue_system.py
import pytest
from backend.chat_routes import check_dialogue_triggers

@pytest.mark.asyncio
async def test_clue_trigger():
    """测试线索触发"""
    triggers = [
        {
            "trigger_keywords": ["钥匙", "书房钥匙"],
            "unlocked_clue_id": "clue_001",
            "priority": 10
        }
    ]
    
    # 测试匹配
    result = await check_dialogue_triggers(
        "请问你知道钥匙在哪里吗？",
        triggers,
        []
    )
    assert result == "clue_001"
    
    # 测试不匹配
    result = await check_dialogue_triggers(
        "今天天气怎么样？",
        triggers,
        []
    )
    assert result is None
```

#### 17.1.2 前端测试

```javascript
// src/components/__tests__/ChatPanel.test.jsx
import { render, screen, fireEvent } from '@testing-library/react';
import ChatPanel from '../ChatPanel';

test('发送消息', () => {
  render(<ChatPanel />);
  
  const input = screen.getByPlaceholderText('输入消息...');
  const button = screen.getByText('发送');
  
  fireEvent.change(input, { target: { value: '你好' } });
  fireEvent.click(button);
  
  expect(screen.getByText('你好')).toBeInTheDocument();
});
```

### 17.2 集成测试

```python
# tests/test_game_flow.py
@pytest.mark.asyncio
async def test_complete_game_flow():
    """测试完整游戏流程"""
    
    # 1. 开始游戏
    session = await start_game(player_id="test", case_id=1)
    assert session['current_act'] == 1
    
    # 2. 发送消息
    response = await send_message(
        session_id=session['id'],
        message="请问钥匙在哪里？",
        character_id=1
    )
    assert len(response['new_clues']) > 0
    
    # 3. 检查幕转换
    # ... 继续测试
```

### 17.3 性能测试

```python
# tests/test_performance.py
import asyncio
import time

async def test_concurrent_requests():
    """测试并发请求"""
    start_time = time.time()
    
    # 100 个并发请求
    tasks = [
        send_message(...) 
        for _ in range(100)
    ]
    
    await asyncio.gather(*tasks)
    
    duration = time.time() - start_time
    print(f"100 requests in {duration:.2f}s")
    assert duration < 10  # 应该在10秒内完成
```

---

## 18. 项目文档

### 18.1 文档结构

```
docs/
├── README.md                          # 文档索引
├── ARCHITECTURE.md                    # 架构文档
├── AI_DATA_FLOW.md                    # AI 数据流
├── DATABASE_COLUMN_MAPPING.md         # 数据库映射
├── GEMINI_CACHING_SETUP.md            # Gemini Caching 配置
├── CACHING_COMPARISON.md              # 成本对比
├── GAME_FLOW_SYSTEM_PROMPT.md         # 游戏流程设计
├── CUSTOM_LLM_CONFIG.md               # 自定义模型配置
└── STORY_GENERATION_GUIDE.md          # 故事生成指南
```

### 18.2 API 文档

FastAPI 自动生成 API 文档：
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 18.3 代码注释规范

```python
def generate_npc_response(
    character: Dict,
    player_message: str,
    context: Dict,
    discovered_clues: List[str],
    dialogue_history: List[Dict] = None
) -> Dict:
    """
    生成 NPC 回应
    
    Args:
        character: 角色信息字典
        player_message: 玩家消息
        context: 当前上下文（幕、案件等）
        discovered_clues: 已发现的线索列表
        dialogue_history: 对话历史（可选）
    
    Returns:
        Dict: 包含 response, emotion, should_trigger_clue
    
    Example:
        >>> response = await generate_npc_response(
        ...     character={'name': '管家', ...},
        ...     player_message='你好',
        ...     context={'act_name': '第一幕'},
        ...     discovered_clues=['clue_001']
        ... )
        >>> print(response['response'])
        '您好，有什么可以帮您的吗？'
    """
    pass
```

---

## 19. 常见问题 (FAQ)

### 19.1 技术问题

**Q: 如何切换 AI 提供商？**
```bash
# 编辑 backend/.env
AI_PROVIDER=openai  # 或 gemini, anthropic
OPENAI_API_KEY=your_key
```

**Q: 如何启用 Context Caching？**
```bash
# 编辑 backend/.env
USE_CONTEXT_CACHING=true
GOOGLE_API_KEY=your_google_api_key
```

**Q: 数据库连接失败怎么办？**
```bash
# 检查数据库是否运行
psql -U postgres -l

# 检查配置
cat backend/.env | grep DB_
```

### 19.2 游戏问题

**Q: 如何添加新案件？**
```bash
# 使用导入工具
python tools/import_to_database.py data/new_case.json
```

**Q: 线索不触发怎么办？**
- 检查关键词是否匹配
- 查看 dialogue_triggers 表
- 确认线索未被发现

**Q: 幕不转换怎么办？**
- 检查转换条件
- 查看 act_transitions 表
- 确认所有条件已满足

### 19.3 成本问题

**Q: 如何降低 AI 成本？**
1. 启用 Gemini Context Caching（降低 89%）
2. 限制对话历史长度
3. 使用更便宜的模型（如 gemini-1.5-flash）

**Q: 如何监控 Token 使用？**
- 查看 AI 提供商控制台
- 使用日志记录 Token 用量
- 实现 Token 监控系统

---

## 20. 总结

### 20.1 项目特点

✅ **自然对话交互** - 真实的 AI 对话体验  
✅ **对话触发线索** - 创新的游戏机制  
✅ **多幕剧情结构** - 引人入胜的故事推进  
✅ **成本优化** - Gemini Caching 降低 89% 成本  
✅ **易于扩展** - 模块化设计，轻松添加新内容  
✅ **完整文档** - 详细的技术文档和使用指南

### 20.2 技术亮点

- **单 Agent 多角色架构** - 简化架构，降低成本
- **Gemini Context Caching** - 创新的成本优化方案
- **自动对话记忆** - AI 自动管理对话历史
- **灵活的 AI 集成** - 支持多种 AI 提供商
- **完整的游戏系统** - 线索、幕转换、角色管理

### 20.3 未来规划

#### 短期（1-3 个月）
- [ ] 添加更多案件
- [ ] 优化 UI/UX
- [ ] 添加成就系统
- [ ] 实现多人游戏

#### 中期（3-6 个月）
- [ ] 移动端适配
- [ ] 添加语音对话
- [ ] 实现案件编辑器
- [ ] 社区分享功能

#### 长期（6-12 个月）
- [ ] AI 生成案件
- [ ] 多语言支持
- [ ] VR/AR 体验
- [ ] 商业化运营

---

## 附录

### A. 快速命令参考

```bash
# 开发环境
start_all.bat              # 启动所有服务
stop_all.bat               # 停止所有服务
rebuild_database.bat       # 重建数据库

# 配置
configure_llm.bat          # 配置 LLM
configure_gemini_caching.bat  # 配置 Gemini Caching

# 测试
cd backend && python test_gemini_caching.py  # 测试 Caching

# Docker
docker-compose up -d       # 启动 Docker 服务
docker-compose logs -f     # 查看日志
docker-compose down        # 停止服务
```

### B. 环境变量完整列表

```bash
# 数据库
DB_HOST=localhost
DB_PORT=5433
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=detective_game

# AI 服务
AI_PROVIDER=gemini
GOOGLE_API_KEY=your_key
OPENAI_API_KEY=your_key
ANTHROPIC_API_KEY=your_key

# Gemini Caching
USE_CONTEXT_CACHING=true
CACHE_TTL_MINUTES=60
GEMINI_MODEL=gemini-1.5-pro-002

# 自定义模型
OPENAI_BASE_URL=https://custom-api.com/v1
OPENAI_MODEL=custom-model

# 服务器
HOST=0.0.0.0
PORT=8000
```

### C. 相关链接

- **项目仓库**: [GitHub](https://github.com/your-repo)
- **在线演示**: [Demo](https://your-demo.com)
- **文档站点**: [Docs](https://your-docs.com)
- **问题反馈**: [Issues](https://github.com/your-repo/issues)

---

**文档结束**

如有问题，请参考相关文档或提交 Issue。

祝你使用愉快！🎮✨
