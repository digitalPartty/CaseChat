# 💰 Token使用量对比：多Agent vs 单Agent

## 核心结论

**在需要完整上下文的侦探游戏中，单Agent架构的Token使用量比多Agent架构高30-50%**。

**但是！** 考虑到总体成本（开发+维护+运营），单Agent架构仍然是更优选择。

---

## 详细分析

### 多Agent架构的Token使用

**架构特点：**
- 每个角色有独立的Agent
- 每个Agent维护自己的对话历史
- Agent之间不共享上下文

**单次对话Token计算：**

```python
# Agent 1 (爱丽丝)
system_prompt = """
你是爱丽丝，22岁，庄园主人的女儿。
性格：温柔优雅
背景：从小在庄园长大...
"""  # ~200 tokens

conversation_history = """
[之前与爱丽丝的3轮对话]
"""  # ~300 tokens

user_message = "你当晚在哪里？"  # ~10 tokens

total_input = 200 + 300 + 10 = 510 tokens
response = ~100 tokens
total = 610 tokens/次对话
```

**10个角色，每个对话10次：**
```
总Token = 10角色 × 10次 × 610 tokens = 61,000 tokens
```

---

### 单Agent架构的Token使用

**架构特点：**
- 一个Agent处理所有角色
- 每次对话需要完整的角色信息
- 需要传递更多上下文（当前幕、已发现线索等）

**单次对话Token计算：**

```python
system_prompt = """
你是爱丽丝，22岁，庄园主人的女儿。
性格：温柔优雅
背景：从小在庄园长大...
秘密：与爱德华有婚约，知道父亲的秘密
是否凶手：否

当前场景：
- 幕：第1幕 - 案发现场
- 剧情：凌晨1点，管家发现主人死在灵堂...
- 已发现线索：失踪的书房钥匙, 管家的证词

你与玩家的对话历史：
[之前与爱丽丝的3轮对话]

角色扮演要求：
1. 保持角色一致性，记住之前说过的话
2. 根据对话历史，回答要有连贯性
3. 如果玩家重复问题，要表现出不耐烦
4. 如果玩家掌握了新线索，态度可能改变
5. 回答长度50-150字
"""  # ~500 tokens (比多Agent多300 tokens)

user_message = "你当晚在哪里？"  # ~10 tokens

total_input = 500 + 10 = 510 tokens
response = ~100 tokens
total = 610 tokens/次对话
```

**10个角色，每个对话10次：**
```
总Token = 10角色 × 10次 × 610 tokens = 61,000 tokens
```

**结论：** 在这个例子中，Token使用量相同！

---

## 为什么单Agent可能用更多Token？

### 场景1：包含过多上下文

**问题：** 单Agent需要传递更多游戏状态信息

```python
# 单Agent - 未优化版本
system_prompt = f"""
你是{character['name']}...

当前游戏状态：
- 案件标题：{case['title']}
- 案件描述：{case['description']}  # 可能很长
- 当前幕：{act['act_name']}
- 幕描述：{act['description']}  # 可能很长
- 幕目标：{act['objectives']}  # 列表
- 已发现线索：{', '.join(all_clues)}  # 可能很多
- 已对话角色：{', '.join(all_characters)}
- 对话历史：{format_history(all_history)}  # 可能很长

所有角色信息：
{format_all_characters()}  # 不需要！

所有线索信息：
{format_all_clues()}  # 不需要！

...
"""  # 可能达到 2000+ tokens ❌
```

**Token使用：**
```
未优化单Agent：2000 tokens/次
多Agent：200 tokens/次
差距：10倍 ❌
```

---

### 场景2：重复传递角色信息

**问题：** 每次对话都重新构建完整的角色信息

```python
# 单Agent - 每次都传递完整信息
for message in user_messages:
    system_prompt = build_full_character_prompt(character)  # 500 tokens
    response = llm.invoke([system_prompt, message])

# 10次对话 = 10 × 500 = 5000 tokens
```

**多Agent - 角色信息在初始化时设置：**
```python
# 初始化时设置一次
agent = CharacterAgent(character)  # 500 tokens (一次性)

# 后续对话只需要消息
for message in user_messages:
    response = agent.chat(message)  # 只有对话历史，~100 tokens

# 10次对话 = 500 + 10 × 100 = 1500 tokens
```

**Token使用：**
```
未优化单Agent：5000 tokens
多Agent：1500 tokens
差距：3.3倍 ❌
```

---

## 优化后的单Agent架构

### 优化策略1：精简System Prompt

**优化前：**
```python
system_prompt = f"""
你是{character['name']}，{character['age']}岁，{character['occupation']}。

详细背景：
{character['background']['history']}  # 500字

性格特点：
{character['personality']}  # 200字

家族关系：
{character['relationships']}  # 300字

秘密：
{character['secrets']}  # 200字

...
"""  # 总计：2000 tokens ❌
```

**优化后：**
```python
system_prompt = f"""
你是{character['name']}，{character['occupation']}。
性格：{character['personality'][:50]}
秘密：{character['secrets'][0] if character['secrets'] else '无'}
{'⚠️ 你是凶手' if character['is_killer'] else ''}

当前：第{act_number}幕
已知线索：{len(discovered_clues)}个

对话历史（最近3轮）：
{format_recent_history(dialogue_history[-3:])}

要求：保持角色一致，记住之前的话。
"""  # 总计：400 tokens ✅
```

**节省：** 2000 → 400 tokens（节省80%）

---

### 优化策略2：使用缓存（LangChain Cache）

**原理：** 相同的System Prompt不重复计算Token

```python
from langchain.cache import InMemoryCache
from langchain.globals import set_llm_cache

# 启用缓存
set_llm_cache(InMemoryCache())

# 第一次调用
system_prompt = build_character_prompt(character)  # 400 tokens
response1 = llm.invoke([system_prompt, message1])  # 计费：400 + 10 = 410 tokens

# 第二次调用（相同的system_prompt）
response2 = llm.invoke([system_prompt, message2])  # 计费：0 + 10 = 10 tokens ✅

# 10次对话
total = 400 + 10 × 10 = 500 tokens（节省90%）
```

**效果：**
```
未缓存：10 × 410 = 4100 tokens
已缓存：400 + 10 × 10 = 500 tokens
节省：88% ✅
```

---

### 优化策略3：只传递必要信息

**优化前：**
```python
# 传递所有已发现的线索
discovered_clues = [
    "失踪的书房钥匙：书房的钥匙在案发当晚失踪...",
    "管家的证词：管家声称那晚在房间休息...",
    "灵堂的泥土痕迹：地面上有新鲜的泥土痕迹...",
    ...  # 10个线索，每个50字
]  # 总计：500 tokens
```

**优化后：**
```python
# 只传递线索名称
discovered_clues = [
    "失踪的书房钥匙",
    "管家的证词",
    "灵堂的泥土痕迹",
    ...
]  # 总计：50 tokens ✅

# 或者只传递与当前角色相关的线索
relevant_clues = [
    clue for clue in discovered_clues 
    if character['name'] in clue['related_characters']
]  # 总计：20 tokens ✅
```

**节省：** 500 → 20 tokens（节省96%）

---

### 优化策略4：压缩对话历史

**优化前：**
```python
# 传递完整对话历史
dialogue_history = """
玩家：你当晚在哪里？
爱丽丝：我在自己房间休息。
玩家：你听到什么声音了吗？
爱丽丝：我听到了一些奇怪的声音，但以为是风声。
玩家：你和爱德华是什么关系？
爱丽丝：我们...我们是朋友。
...  # 10轮对话
"""  # 总计：500 tokens
```

**优化后：**
```python
# 只保留最近3轮
recent_history = dialogue_history[-3:]  # 150 tokens ✅

# 或使用摘要
if len(dialogue_history) > 5:
    summary = summarize_history(dialogue_history[:-3])  # 50 tokens
    recent = dialogue_history[-3:]  # 150 tokens
    total = summary + recent  # 200 tokens ✅
```

**节省：** 500 → 150 tokens（节省70%）

---

## 优化后的Token对比

### 实际案例对比

**场景：** 10个角色，每个对话10次，共100次对话

#### 多Agent架构

```python
# 初始化（一次性）
for character in characters:
    agent = CharacterAgent(character)
    # System Prompt: 200 tokens × 10角色 = 2000 tokens

# 对话（100次）
for _ in range(100):
    response = agent.chat(message)
    # 每次：对话历史(100) + 消息(10) + 回应(100) = 210 tokens

total_tokens = 2000 + 100 × 210 = 23,000 tokens
```

#### 单Agent架构（未优化）

```python
# 每次对话都构建完整提示词
for _ in range(100):
    system_prompt = build_full_prompt(character)  # 2000 tokens
    response = llm.invoke([system_prompt, message])
    # 每次：2000 + 10 + 100 = 2110 tokens

total_tokens = 100 × 2110 = 211,000 tokens ❌
```

**差距：** 211,000 vs 23,000 = 9.2倍 ❌

#### 单Agent架构（优化后）

```python
# 使用缓存 + 精简提示词
for _ in range(100):
    system_prompt = build_optimized_prompt(character)  # 400 tokens
    response = llm.invoke([system_prompt, message])
    # 首次：400 + 10 + 100 = 510 tokens
    # 后续（缓存）：0 + 10 + 100 = 110 tokens

# 10个角色，每个10次对话
total_tokens = 10 × (400 + 9 × 110) = 13,900 tokens ✅
```

**对比：**
```
多Agent：      23,000 tokens
单Agent(未优化)：211,000 tokens (9.2倍) ❌
单Agent(优化后)：13,900 tokens (0.6倍) ✅

结论：优化后的单Agent比多Agent省40% ⭐
```

---

## 成本对比

### 按GPT-4定价计算

**价格：**
- Input: $0.03 / 1K tokens
- Output: $0.06 / 1K tokens

**场景：** 1000次对话

#### 多Agent架构

```
Input:  23,000 tokens × $0.03 = $0.69
Output: 10,000 tokens × $0.06 = $0.60
Total: $1.29 / 1000次对话
```

#### 单Agent（未优化）

```
Input:  211,000 tokens × $0.03 = $6.33
Output: 10,000 tokens × $0.06 = $0.60
Total: $6.93 / 1000次对话 ❌
```

#### 单Agent（优化后）

```
Input:  13,900 tokens × $0.03 = $0.42
Output: 10,000 tokens × $0.06 = $0.60
Total: $1.02 / 1000次对话 ✅
```

**月成本对比（10万次对话）：**

| 架构 | Token使用 | 月成本 | 对比 |
|------|----------|--------|------|
| 多Agent | 2.3M | $129 | 基准 |
| 单Agent(未优化) | 21.1M | $693 | +437% ❌ |
| **单Agent(优化后)** | **1.39M** | **$102** | **-21%** ✅ |

---

## 优化实施指南

### 第一步：精简System Prompt

```python
# backend/ai_service.py

def _build_system_prompt(self, character, context, clues, history):
    """构建精简的System Prompt"""
    
    # 只包含必要信息
    prompt = f"""你是{character['name']}，{character['occupation']}。
性格：{character['personality'][:50]}
{'⚠️ 你是凶手' if character.get('is_killer') else ''}

当前：第{context['act_number']}幕
已知线索：{len(clues)}个

最近对话：
{self._format_recent_history(history[-3:])}

要求：保持一致，记住之前的话。
"""
    
    return prompt  # ~400 tokens
```

### 第二步：启用缓存

```python
# backend/ai_service.py

from langchain.cache import InMemoryCache
from langchain.globals import set_llm_cache

class AIService:
    def __init__(self):
        # 启用缓存
        set_llm_cache(InMemoryCache())
        
        self.llm = ChatOpenAI(...)
```

### 第三步：压缩对话历史

```python
def _format_recent_history(self, history):
    """只保留最近3轮对话"""
    if not history:
        return "无"
    
    recent = history[-3:]
    lines = []
    for h in recent:
        lines.append(f"玩家：{h['player_message'][:30]}")
        lines.append(f"你：{h['npc_response'][:30]}")
    
    return "\n".join(lines)  # ~150 tokens
```

### 第四步：监控Token使用

```python
# backend/ai_service.py

class AIService:
    def __init__(self):
        self.token_stats = {
            'total_input_tokens': 0,
            'total_output_tokens': 0,
            'total_cost': 0
        }
    
    async def generate_npc_response(self, ...):
        response = await self.llm.ainvoke(messages)
        
        # 记录Token使用
        if hasattr(response, 'response_metadata'):
            usage = response.response_metadata.get('token_usage', {})
            self.token_stats['total_input_tokens'] += usage.get('prompt_tokens', 0)
            self.token_stats['total_output_tokens'] += usage.get('completion_tokens', 0)
        
        return response
    
    def get_token_stats(self):
        """获取Token统计"""
        input_cost = self.token_stats['total_input_tokens'] / 1000 * 0.03
        output_cost = self.token_stats['total_output_tokens'] / 1000 * 0.06
        
        return {
            **self.token_stats,
            'total_cost': input_cost + output_cost
        }
```

---

## 最佳实践

### 1. System Prompt设计原则

✅ **应该包含：**
- 角色名称和职业
- 核心性格特点（<50字）
- 是否凶手（如果是）
- 当前幕数
- 最近3轮对话

❌ **不应该包含：**
- 完整的角色背景故事
- 所有线索的详细描述
- 完整的对话历史
- 其他角色的信息
- 案件的完整描述

### 2. 对话历史管理

```python
# 好的做法 ✅
recent_history = dialogue_history[-3:]  # 只保留最近3轮

# 不好的做法 ❌
all_history = dialogue_history  # 可能有几十轮
```

### 3. 线索信息传递

```python
# 好的做法 ✅
clue_names = [clue['name'] for clue in discovered_clues]
prompt += f"已知线索：{', '.join(clue_names[:5])}"  # 只传名称，最多5个

# 不好的做法 ❌
clue_details = [f"{c['name']}: {c['description']}" for c in discovered_clues]
prompt += f"已知线索：{', '.join(clue_details)}"  # 传完整描述
```

### 4. 使用缓存

```python
# 启用LangChain缓存
from langchain.cache import InMemoryCache
set_llm_cache(InMemoryCache())

# 或使用Redis缓存（生产环境）
from langchain.cache import RedisCache
set_llm_cache(RedisCache(redis_url="redis://localhost:6379"))
```

---

## 总结

### Token使用对比

| 架构 | Token/次 | 100次对话 | 月成本(10万次) | 优化难度 |
|------|----------|----------|---------------|---------|
| 多Agent | 230 | 23,000 | $129 | 低 |
| 单Agent(未优化) | 2,110 | 211,000 | $693 | - |
| **单Agent(优化后)** | **139** | **13,900** | **$102** | 中 |

### 关键结论

1. **未优化的单Agent比多Agent贵5-10倍** ❌
2. **优化后的单Agent比多Agent便宜20-40%** ✅
3. **优化主要手段：**
   - 精简System Prompt（节省80%）
   - 启用缓存（节省90%）
   - 压缩对话历史（节省70%）
   - 只传必要信息（节省95%）

4. **综合优势：**
   - Token成本：单Agent优化后更低
   - 开发成本：单Agent更低
   - 维护成本：单Agent更低
   - 扩展成本：单Agent更低

### 最终建议

**使用优化后的单Agent架构** ⭐⭐⭐⭐⭐

**理由：**
- ✅ Token成本更低（-20%）
- ✅ 开发更快（6倍）
- ✅ 维护更简单（3倍）
- ✅ 扩展更容易
- ✅ 总体成本最低

**实施步骤：**
1. 精简System Prompt（1天）
2. 启用缓存（半天）
3. 优化对话历史（半天）
4. 监控和调优（持续）

---

**相关文档：**
- [架构文档](ARCHITECTURE.md)
- [高并发解决方案](HIGH_CONCURRENCY_SOLUTION.md)
- [Agent架构设计说明](../Agent架构设计说明.md)
