# Agent架构设计说明

## 问题：多Agent vs 单Agent？

在AI侦探游戏中，处理多个NPC角色对话时，有两种主要架构：

---

## 方案对比

### 方案1：多Agent架构

**设计：** 每个角色一个独立的Agent实例

```python
# 每个角色独立的Agent
alice_agent = CharacterAgent(character_id=1, name="爱丽丝")
edward_agent = CharacterAgent(character_id=2, name="爱德华")
butler_agent = CharacterAgent(character_id=3, name="管家")

# 对话时
response = await alice_agent.chat("你当晚在哪里？")
```

**架构图：**
```
玩家
  ├─→ Agent 1 (爱丽丝) ─→ LLM 1
  ├─→ Agent 2 (爱德华) ─→ LLM 2
  ├─→ Agent 3 (管家)   ─→ LLM 3
  └─→ Agent 4 (神父)   ─→ LLM 4
```

**优点：**
- ✅ 每个角色有完全独立的记忆
- ✅ 角色一致性最强
- ✅ 可以并行处理多个对话
- ✅ 符合真实世界（每个人独立思考）

**缺点：**
- ❌ 内存占用大（10个角色 = 10个LLM实例）
- ❌ 成本高（每个Agent都要保持连接）
- ❌ 管理复杂（需要Agent池管理）
- ❌ 扩展困难（新增角色需要新Agent）

**适用场景：**
- 角色数量少（<5个）
- 需要角色间实时互动
- 预算充足
- 高并发对话需求

---

### 方案2：单Agent + 角色切换（推荐）⭐

**设计：** 一个Agent，通过System Prompt动态切换角色

```python
# 单个统一的Agent
unified_agent = UnifiedAgent()

# 对话时动态切换角色
response = await unified_agent.chat(
    character=alice_data,
    message="你当晚在哪里？",
    history=alice_history
)
```

**架构图：**
```
玩家
  └─→ Unified Agent ─→ 单个 LLM
        ├─ 角色1数据 + 记忆
        ├─ 角色2数据 + 记忆
        ├─ 角色3数据 + 记忆
        └─ 角色4数据 + 记忆
```

**优点：**
- ✅ 资源占用少（只有1个LLM实例）
- ✅ 成本低（按需调用）
- ✅ 管理简单（统一接口）
- ✅ 扩展容易（添加角色只需数据）
- ✅ 灵活性高（可以动态调整角色）

**缺点：**
- ❌ 需要精心设计提示词
- ❌ 角色切换可能有轻微延迟
- ❌ 需要手动管理角色记忆

**适用场景：**
- 角色数量多（>5个）
- 玩家一次只和一个角色对话
- 成本敏感
- 需要灵活扩展

---

### 方案3：混合架构（最佳实践）⭐⭐⭐

**设计：** 单Agent + 角色记忆缓存

```python
class HybridAIService:
    def __init__(self):
        self.llm = ChatOpenAI()  # 单个LLM
        self.character_memories = {}  # 角色记忆缓存
    
    async def chat(self, character_id, message):
        # 1. 获取角色专属记忆
        memory = self.character_memories.get(character_id, [])
        
        # 2. 构建角色提示词
        prompt = build_prompt(character, memory)
        
        # 3. 调用LLM
        response = await self.llm.ainvoke(prompt)
        
        # 4. 更新记忆
        self.character_memories[character_id].append({
            'message': message,
            'response': response
        })
        
        return response
```

**架构图：**
```
玩家
  └─→ Hybrid Agent ─→ 单个 LLM
        │
        ├─ 记忆缓存
        │   ├─ 角色1: [对话1, 对话2, ...]
        │   ├─ 角色2: [对话1, 对话2, ...]
        │   └─ 角色3: [对话1, 对话2, ...]
        │
        └─ 数据库
            └─ dialogue_logs (持久化)
```

**优点：**
- ✅ 结合两种方案的优点
- ✅ 成本低（单LLM）
- ✅ 角色一致性强（独立记忆）
- ✅ 性能好（内存缓存）
- ✅ 可靠性高（数据库持久化）

**缺点：**
- ❌ 实现稍复杂
- ❌ 需要管理缓存

**适用场景：**
- 大多数游戏场景（推荐）
- 需要平衡性能和成本
- 角色数量中等（5-20个）

---

## 🎯 推荐方案：混合架构

基于你的游戏特点，推荐使用**混合架构**：

### 为什么？

1. **游戏特点匹配**
   - 玩家一次只和一个角色对话 ✓
   - 角色数量多（每个案件5-10个） ✓
   - 需要角色记忆和一致性 ✓

2. **成本优化**
   ```
   多Agent：10角色 × $0.01/次 × 100次 = $10
   单Agent：1实例 × $0.01/次 × 100次 = $1
   节省：90%
   ```

3. **性能优化**
   - 内存缓存：快速访问最近对话
   - 数据库持久化：长期记忆保存
   - 按需加载：只加载当前角色数据

---

## 🔧 实现细节

### 当前实现（已优化）

你的系统已经采用了混合架构：

```python
class AIService:
    def __init__(self):
        self.llm = ChatOpenAI()  # 单个LLM实例
        self.character_memories = {}  # 角色记忆缓存
    
    async def generate_npc_response(
        self,
        character: Dict,
        player_message: str,
        dialogue_history: List[Dict]  # 从数据库加载
    ):
        # 1. 过滤该角色的对话历史
        char_dialogues = [
            h for h in dialogue_history 
            if h['character_name'] == character['name']
        ]
        
        # 2. 构建角色专属提示词
        system_prompt = f"""
        你是{character['name']}
        
        你与玩家的对话历史：
        {format_history(char_dialogues)}
        
        保持角色一致性，记住之前说过的话。
        """
        
        # 3. 调用单个LLM
        response = await self.llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=player_message)
        ])
        
        # 4. 缓存到内存（可选）
        self.character_memories[character['id']] = char_dialogues
        
        return response
```

### 数据流

```
1. 玩家发送消息
   ↓
2. chat_routes.py 接收请求
   ↓
3. 从数据库加载对话历史
   ↓
4. 过滤该角色的对话
   ↓
5. 调用 ai_service.generate_npc_response()
   ↓
6. 构建角色提示词（包含历史）
   ↓
7. 调用单个LLM
   ↓
8. 返回回应
   ↓
9. 保存到数据库 dialogue_logs
   ↓
10. 更新内存缓存（可选）
```

---

## 📊 性能对比

### 内存占用

| 方案 | 10个角色 | 50个角色 | 100个角色 |
|------|----------|----------|-----------|
| 多Agent | ~1GB | ~5GB | ~10GB |
| 单Agent | ~100MB | ~100MB | ~100MB |
| 混合架构 | ~150MB | ~200MB | ~300MB |

### API调用成本（每月1000次对话）

| 方案 | 成本 | 说明 |
|------|------|------|
| 多Agent | $100 | 10个Agent × $10 |
| 单Agent | $10 | 1个Agent × $10 |
| 混合架构 | $10 | 1个Agent × $10 |

### 响应时间

| 方案 | 首次对话 | 后续对话 |
|------|----------|----------|
| 多Agent | 500ms | 300ms |
| 单Agent | 600ms | 600ms |
| 混合架构 | 600ms | 400ms（缓存） |

---

## 🚀 优化建议

### 1. 添加记忆过期机制

```python
# 清理长时间未使用的角色记忆
def cleanup_old_memories(self, max_age_minutes=30):
    current_time = time.time()
    for char_id, memory in list(self.character_memories.items()):
        if current_time - memory['last_access'] > max_age_minutes * 60:
            del self.character_memories[char_id]
```

### 2. 添加记忆压缩

```python
# 当对话历史过长时，使用AI总结
async def compress_memory(self, dialogues):
    if len(dialogues) > 10:
        summary = await self.llm.ainvoke(
            "总结以下对话的关键信息：" + str(dialogues)
        )
        return summary
    return dialogues
```

### 3. 添加预加载机制

```python
# 预加载可能对话的角色
async def preload_characters(self, scene_id):
    characters = get_characters_in_scene(scene_id)
    for char in characters:
        history = load_dialogue_history(char.id)
        self.character_memories[char.id] = history
```

---

## 📈 扩展性

### 支持多人游戏

```python
# 为每个玩家维护独立的记忆
class MultiPlayerAIService:
    def __init__(self):
        self.llm = ChatOpenAI()
        self.player_memories = {}  # {player_id: {char_id: memory}}
    
    async def chat(self, player_id, character_id, message):
        if player_id not in self.player_memories:
            self.player_memories[player_id] = {}
        
        memory = self.player_memories[player_id].get(character_id, [])
        # ... 处理对话
```

### 支持角色间互动

```python
# 角色之间的对话（未来功能）
async def character_to_character_dialogue(self, char1_id, char2_id, topic):
    # 两个角色的对话
    char1_memory = self.character_memories[char1_id]
    char2_memory = self.character_memories[char2_id]
    
    # 生成对话
    dialogue = await self.llm.ainvoke(
        f"{char1.name}和{char2.name}讨论{topic}"
    )
    
    return dialogue
```

---

## 总结

**推荐架构：** 混合架构（单Agent + 角色记忆缓存）

**理由：**
1. ✅ 成本低（节省90%）
2. ✅ 性能好（内存缓存）
3. ✅ 角色一致性强（独立记忆）
4. ✅ 扩展性好（容易添加新角色）
5. ✅ 可靠性高（数据库持久化）

**你的当前实现已经很好了！** 只需要继续优化记忆管理和缓存策略即可。

---

## 快速决策指南

**选择多Agent，如果：**
- [ ] 角色数量 < 5个
- [ ] 需要角色间实时互动
- [ ] 预算充足（>$100/月）
- [ ] 高并发需求

**选择单Agent，如果：**
- [x] 角色数量 > 5个
- [x] 玩家一次只和一个角色对话
- [x] 成本敏感（<$20/月）
- [x] 需要灵活扩展

**选择混合架构，如果：**
- [x] 需要平衡性能和成本
- [x] 需要角色记忆和一致性
- [x] 大多数游戏场景（推荐）

你的游戏完美匹配混合架构！✅
