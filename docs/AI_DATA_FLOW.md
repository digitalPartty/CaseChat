# 🤖 AI数据流详解

## 📊 线索信息如何传递给大模型

### 完整流程图

```
玩家输入消息
    ↓
前端 ChatPanel.jsx
    ↓
API调用 gameApi.sendMessage()
    ↓
后端 chat_routes.py → send_message()
    ↓
┌─────────────────────────────────────┐
│ 1. 从数据库获取数据                  │
│    - 玩家进度 (player_progress)      │
│    - 案件信息 (cases)                │
│    - 角色信息 (characters)           │
│    - 已发现线索 (clues)              │
│    - 对话触发器 (dialogue_triggers)  │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 2. 准备AI上下文数据                  │
│    - character: 角色完整信息         │
│    - player_message: 玩家消息        │
│    - context: 当前幕、案件标题       │
│    - discovered_clues: 已发现线索名  │
└─────────────────────────────────────┘
    ↓
ai_service.py → generate_npc_response()
    ↓
┌─────────────────────────────────────┐
│ 3. 构建System Prompt                │
│    包含：                            │
│    - 角色信息（年龄、职业、性格）    │
│    - 角色背景和秘密                  │
│    - 是否凶手                        │
│    - 说话风格                        │
│    - 当前幕信息                      │
│    - 已发现的线索列表 ⭐             │
└─────────────────────────────────────┘
    ↓
LangChain → 调用大模型
    ↓
大模型生成回应
    ↓
返回给玩家
```

---

## 🔍 详细代码分析

### 步骤1：获取已发现的线索

**位置：** `backend/chat_routes.py` 第58-63行

```python
# 获取已发现的线索
discovered_clues = await conn.fetch("""
    SELECT name FROM clues 
    WHERE clue_id = ANY($1::int[])
""", progress['clues_discovered'])

clue_names = [clue['name'] for clue in discovered_clues]
```

**说明：**
- 从 `player_progress` 表获取玩家已发现的线索ID列表
- 查询 `clues` 表获取这些线索的名称
- 转换为字符串列表 `clue_names`

**示例数据：**
```python
clue_names = [
    "失踪的书房钥匙",
    "管家的证词",
    "灵堂的泥土痕迹"
]
```

---

### 步骤2：准备上下文数据

**位置：** `backend/chat_routes.py` 第70-78行

```python
# 使用AI生成回应
context = {
    "act_name": f"第{progress['current_act_number']}幕",
    "case_title": case['title']
}

ai_response = await ai_service.generate_npc_response(
    character=dict(character),
    player_message=chat_req.message,
    context=context,
    discovered_clues=clue_names  # ⭐ 线索列表传递给AI
)
```

**传递的数据：**
- `character`: 角色的完整信息（从数据库查询）
- `player_message`: 玩家的输入消息
- `context`: 当前游戏状态（幕数、案件标题）
- `discovered_clues`: **已发现的线索名称列表** ⭐

---

### 步骤3：构建AI提示词

**位置：** `backend/ai_service.py` 第35-67行

```python
system_prompt = f"""你正在扮演角色：{character['name']}

角色信息：
- 年龄：{character.get('age', '未知')}
- 职业：{character.get('occupation', '未知')}
- 性格：{character.get('personality', '未知')}
- 背景：{character.get('background', '未知')}
- 秘密：{character.get('secrets', '未知')}
- 是否凶手：{character.get('is_killer', False)}

说话风格：{character.get('dialogue_style', '自然对话')}

当前情况：
- 当前幕：{context.get('act_name', '第一幕')}
- 已发现线索：{', '.join(discovered_clues) if discovered_clues else '无'}  ⭐

要求：
1. 严格按照角色性格和背景回应
2. 如果是凶手，要隐瞒真相但可能留下破绽
3. 如果玩家已掌握相关证据，可以适当透露更多信息  ⭐
4. 回应要自然，符合角色身份
5. 如果玩家问到关键问题，判断是否应该触发新线索

返回JSON格式：
{{
    "response": "角色的回应内容",
    "emotion": "当前情绪（如：紧张、平静、愤怒等）",
    "should_trigger_clue": "如果应该触发线索则返回线索ID，否则返回null",
    "body_language": "肢体语言描述（可选）"
}}
"""
```

**关键点：**
1. **线索列表直接嵌入提示词** - 第15行
2. **指示AI根据已掌握证据调整回应** - 第19行
3. AI可以看到玩家已经知道什么，从而做出更智能的回应

---

## 💡 实际示例

### 场景1：玩家刚开始游戏

**玩家进度：**
```python
discovered_clues = []  # 还没发现任何线索
```

**发送给AI的提示词：**
```
当前情况：
- 当前幕：第1幕
- 已发现线索：无
```

**AI回应：**
```
管家："先生，我只是个普通的管家，那晚我什么都不知道..."
（因为玩家没有证据，管家可以轻松隐瞒）
```

---

### 场景2：玩家发现了关键线索

**玩家进度：**
```python
discovered_clues = [
    "失踪的书房钥匙",
    "管家的证词",
    "灵堂的泥土痕迹",
    "密道入口"
]
```

**发送给AI的提示词：**
```
当前情况：
- 当前幕：第2幕
- 已发现线索：失踪的书房钥匙, 管家的证词, 灵堂的泥土痕迹, 密道入口
```

**玩家提问：**
```
"管家，你说你那晚在房间里，但是灵堂有泥土痕迹通向密道，你怎么解释？"
```

**AI回应：**
```
管家（紧张）："这...这个...好吧，我承认那晚我确实去过灵堂，
但我发誓我没有杀人！我只是...只是想确认主人是否真的..."
（因为玩家有证据，AI判断管家应该部分承认）
```

---

## 🎯 AI如何利用线索信息

### 1. 判断是否应该透露信息

```python
# AI内部逻辑（由大模型自动判断）
if "密道入口" in discovered_clues:
    # 玩家已经知道密道，可以承认去过
    response = "好吧，我承认我知道密道..."
else:
    # 玩家不知道密道，继续隐瞒
    response = "我不知道你在说什么..."
```

### 2. 调整情绪和态度

```python
# 根据玩家掌握的证据数量
if len(discovered_clues) > 5:
    emotion = "紧张"  # 玩家掌握很多证据
else:
    emotion = "平静"  # 玩家证据不足
```

### 3. 决定是否留下破绽

```python
# 如果是凶手且玩家接近真相
if is_killer and len(discovered_clues) > 8:
    # 可能在紧张中说漏嘴
    response += "（不小心提到了只有凶手才知道的细节）"
```

---

## 📋 完整数据结构

### 传递给AI的完整数据

```python
{
    "character": {
        "character_id": 1,
        "name": "管家肯特",
        "age": 55,
        "occupation": "管家",
        "personality": "谨慎、忠诚",
        "background": "在庄园服务30年...",
        "secrets": "知道密道的存在",
        "testimony": "那晚我在房间休息...",
        "is_killer": False,
        "dialogue_style": "礼貌但防备"
    },
    "player_message": "请问您知道钥匙在哪里吗？",
    "context": {
        "act_name": "第1幕",
        "case_title": "庄园密探"
    },
    "discovered_clues": [
        "失踪的书房钥匙",
        "管家的证词",
        "灵堂的泥土痕迹"
    ]
}
```

---

## 🔄 线索触发流程

### 方式1：关键词触发（自动）

**位置：** `backend/chat_routes.py` 第85-106行

```python
# 检查是否触发新线索
triggered_clue_id = await ai_service.check_dialogue_triggers(
    player_message=chat_req.message,
    character_id=chat_req.character_id,
    act_number=progress['current_act_number'],
    triggers=[dict(t) for t in triggers]
)
```

**触发器示例：**
```python
{
    "trigger_keywords": ["钥匙", "门锁", "进入"],
    "unlocked_clue_id": 5,  # 解锁"失踪的书房钥匙"
    "trigger_conditions": {
        "min_dialogue_count": 2
    }
}
```

**流程：**
1. 玩家消息包含关键词"钥匙"
2. 检查前置条件（已对话2次）
3. 条件满足 → 解锁新线索
4. 更新 `player_progress.clues_discovered`
5. 下次对话时，AI会看到这个新线索

---

### 方式2：AI判断触发（智能）

**AI可以在回应中建议触发线索：**

```json
{
    "response": "其实...那天晚上我发现钥匙不见了",
    "emotion": "犹豫",
    "should_trigger_clue": 5  // AI建议触发线索ID 5
}
```

**注意：** 当前实现主要使用关键词触发，AI判断触发可以作为增强功能。

---

## 🎨 提示系统

### 获取提示时的数据流

**位置：** `backend/chat_routes.py` 第145-172行

```python
# 生成提示
hint = await ai_service.generate_hint(
    case_info=dict(case),
    progress=dict(progress),
    undiscovered_clues=[dict(c) for c in undiscovered_clues]
)
```

**发送给AI的数据：**
```python
{
    "case_info": {
        "title": "庄园密探",
        "objectives": ["找出凶手", "还原真相"]
    },
    "progress": {
        "clues_discovered": [1, 2, 3],  # 已发现3个线索
        "characters_talked_to": [1, 2]   # 已对话2个角色
    },
    "undiscovered_clues": [
        {"name": "密道入口", "importance": 5},
        {"name": "遗嘱内容", "importance": 4},
        {"name": "爱德华的秘密", "importance": 5}
    ]
}
```

**AI生成的提示：**
```
"也许你应该仔细调查灵堂的墙壁，那里可能有什么秘密..."
```

---

## 💡 优化建议

### 1. 增强线索上下文

**当前：** 只传递线索名称
```python
discovered_clues = ["失踪的书房钥匙", "管家的证词"]
```

**优化：** 传递线索详细信息
```python
discovered_clues = [
    {
        "name": "失踪的书房钥匙",
        "description": "书房的钥匙在案发当晚失踪",
        "importance": 3
    },
    {
        "name": "管家的证词",
        "description": "管家声称那晚在房间休息",
        "importance": 2
    }
]
```

### 2. 添加线索关联

```python
# 告诉AI哪些线索相互关联
clue_relationships = [
    {
        "clue1": "泥土痕迹",
        "clue2": "密道入口",
        "relationship": "痕迹通向密道"
    }
]
```

### 3. 添加矛盾检测

```python
# 告诉AI哪些线索存在矛盾
contradictions = [
    {
        "clue1": "管家的证词（说在房间）",
        "clue2": "泥土痕迹（通向密道）",
        "contradiction": "管家撒谎了"
    }
]
```

---

## 📊 总结

### 线索信息传递路径

```
数据库 → 后端查询 → 准备数据 → 构建提示词 → 大模型 → 生成回应
  ↑                                                        ↓
  └────────────────── 更新线索列表 ←──────────────────────┘
```

### 关键点

1. ✅ **线索名称列表** 直接嵌入System Prompt
2. ✅ **AI可见玩家进度** 根据已掌握证据调整回应
3. ✅ **动态触发机制** 关键词匹配 + AI判断
4. ✅ **上下文感知** AI知道当前幕、案件信息
5. ✅ **智能提示** 基于未发现线索生成引导

### 数据流向

```
玩家 → 前端 → API → 后端 → 数据库查询 → AI服务 → LangChain → 大模型
                                ↓
                          线索列表嵌入提示词
```

---

**需要修改？** 编辑 `backend/ai_service.py` 中的 `system_prompt`
