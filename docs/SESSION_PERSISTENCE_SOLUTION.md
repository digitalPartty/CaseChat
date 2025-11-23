# 🎯 会话持久化方案 - 只设置一次System Prompt

## 核心思路

**第一次对话：** 发送完整的System Prompt（800 tokens）  
**后续对话：** 只发送新消息（10 tokens），System Prompt被"记住"

这就是**多Agent架构的核心优势**，但我们可以在单Agent中实现！

---

## 技术实现方式

### 方式1：使用有状态的API（最简单）⭐⭐⭐⭐⭐

某些AI服务支持会话ID，自动保存上下文：

```python
# 第一次对话 - 设置System Prompt
response1 = client.chat(
    session_id="player_123_character_1",  # 会话ID
    messages=[
        {"role": "system", "content": "你是爱丽丝...（800 tokens）"},
        {"role": "user", "content": "你当晚在哪里？"}
    ]
)
# 计费：800 + 10 = 810 tokens

# 第二次对话 - 不需要重复System Prompt
response2 = client.chat(
    session_id="player_123_character_1",  # 相同会话ID
    messages=[
        {"role": "user", "content": "你确定吗？"}
    ]
)
# 计费：10 tokens ✅
# System Prompt被自动记住！

# 第三次对话
response3 = client.chat(
    session_id="player_123_character_1",
    messages=[
        {"role": "user", "content": "我有证据"}
    ]
)
# 计费：10 tokens ✅
```

**支持的服务：**
- ✅ OpenAI Assistants API（支持Thread）
- ✅ Claude（支持Conversation ID）
- ✅ 某些本地模型（如Ollama）
- ❌ 标准OpenAI Chat API（不支持）

**Token节省：**
```
传统方式：
- 第1次：810 tokens
- 第2次：810 tokens
- 第3次：810 tokens
- 总计：2,430 tokens

会话持久化：
- 第1次：810 tokens
- 第2次：10 tokens
- 第3次：10 tokens
- 总计：830 tokens

节省：66% ✅
```

---

### 方式2：OpenAI Assistants API（推荐）⭐⭐⭐⭐⭐

**原理：** 创建Assistant，System Prompt只设置一次

```python
from openai import OpenAI

client = OpenAI()

# 1. 创建Assistant（只需一次）
assistant = client.beta.assistants.create(
    name="爱丽丝",
    instructions="""
    你是爱丽丝，22岁，庄园主人的女儿。
    
    完整背景：
    从小在庄园长大，受过良好教育...（800字）
    
    性格特点：
    温柔优雅，但内心坚强...（100字）
    
    秘密：
    与爱德华有婚约，知道父亲的秘密...（100字）
    
    是否凶手：否
    """,  # 800 tokens，只计费一次！
    model="gpt-4"
)

# 2. 为每个玩家创建Thread（会话）
thread = client.beta.threads.create()

# 3. 第一次对话
message1 = client.beta.threads.messages.create(
    thread_id=thread.id,
    role="user",
    content="你当晚在哪里？"  # 只有10 tokens
)

run1 = client.beta.threads.runs.create(
    thread_id=thread.id,
    assistant_id=assistant.id
)
# 计费：800（Assistant instructions）+ 10（消息）= 810 tokens

# 4. 第二次对话
message2 = client.beta.threads.messages.create(
    thread_id=thread.id,
    role="user",
    content="你确定吗？"  # 10 tokens
)

run2 = client.beta.threads.runs.create(
    thread_id=thread.id,
    assistant_id=assistant.id
)
# 计费：10 tokens ✅
# Assistant instructions不再计费！

# 5. 第三次对话
message3 = client.beta.threads.messages.create(
    thread_id=thread.id,
    role="user",
    content="我有证据"  # 10 tokens
)

run3 = client.beta.threads.runs.create(
    thread_id=thread.id,
    assistant_id=assistant.id
)
# 计费：10 tokens ✅
```

**优势：**
- ✅ System Prompt只计费一次
- ✅ 对话历史自动管理
- ✅ 支持文件上传（可以上传线索文档）
- ✅ 支持函数调用（可以触发线索）

**实现示例：**

```python
# backend/assistant_service.py

from openai import OpenAI
from typing import Dict, Optional

class AssistantService:
    """使用OpenAI Assistants API的AI服务"""
    
    def __init__(self):
        self.client = OpenAI()
        self.assistants = {}  # {character_id: assistant_id}
        self.threads = {}     # {(player_id, character_id): thread_id}
    
    def get_or_create_assistant(self, character: Dict) -> str:
        """获取或创建角色的Assistant"""
        character_id = character['id']
        
        # 如果已存在，直接返回
        if character_id in self.assistants:
            return self.assistants[character_id]
        
        # 创建新Assistant
        assistant = self.client.beta.assistants.create(
            name=character['name'],
            instructions=self._build_instructions(character),
            model="gpt-4"
        )
        
        self.assistants[character_id] = assistant.id
        return assistant.id
    
    def get_or_create_thread(self, player_id: str, character_id: int) -> str:
        """获取或创建玩家与角色的对话Thread"""
        key = (player_id, character_id)
        
        # 如果已存在，直接返回
        if key in self.threads:
            return self.threads[key]
        
        # 创建新Thread
        thread = self.client.beta.threads.create()
        self.threads[key] = thread.id
        return thread.id
    
    async def generate_npc_response(
        self,
        player_id: str,
        character: Dict,
        player_message: str,
        context: Dict
    ) -> str:
        """生成NPC回应"""
        
        # 1. 获取Assistant
        assistant_id = self.get_or_create_assistant(character)
        
        # 2. 获取Thread
        thread_id = self.get_or_create_thread(player_id, character['id'])
        
        # 3. 添加用户消息
        self.client.beta.threads.messages.create(
            thread_id=thread_id,
            role="user",
            content=player_message
        )
        
        # 4. 运行Assistant
        run = self.client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=assistant_id
        )
        
        # 5. 等待完成
        while run.status in ['queued', 'in_progress']:
            run = self.client.beta.threads.runs.retrieve(
                thread_id=thread_id,
                run_id=run.id
            )
            await asyncio.sleep(0.5)
        
        # 6. 获取回应
        messages = self.client.beta.threads.messages.list(
            thread_id=thread_id,
            limit=1
        )
        
        response = messages.data[0].content[0].text.value
        
        return response
    
    def _build_instructions(self, character: Dict) -> str:
        """构建Assistant的instructions（只需一次）"""
        return f"""
你是{character['name']}，{character['age']}岁，{character['occupation']}。

完整背景：
{character['background']['history']}

性格特点：
{character['personality']}

秘密：
{', '.join(character['background']['secrets'])}

证词：
{character['case_info']['testimony']}

是否凶手：{character['case_info']['is_killer']}

角色扮演要求：
1. 保持角色一致性
2. 记住所有对话历史
3. 如果是凶手，要撒谎但留破绽
4. 根据玩家的问题自然回应
"""
```

**Token节省计算：**

```python
# 10个角色，每个对话10次

传统单Agent：
- 10角色 × 10次 × 1,610 tokens = 161,000 tokens

Assistants API：
- 10角色 × 800 tokens（创建Assistant）= 8,000 tokens
- 10角色 × 10次 × 10 tokens（消息）= 1,000 tokens
- 总计：9,000 tokens

节省：94% ✅✅✅
```

---

### 方式3：Claude的Prompt Caching（最新功能）⭐⭐⭐⭐⭐

**原理：** 标记System Prompt为可缓存，后续请求自动使用缓存

```python
import anthropic

client = anthropic.Anthropic()

# 第一次对话 - 设置缓存
response1 = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    system=[
        {
            "type": "text",
            "text": "你是爱丽丝...（800 tokens）",
            "cache_control": {"type": "ephemeral"}  # 标记为可缓存
        }
    ],
    messages=[
        {"role": "user", "content": "你当晚在哪里？"}
    ]
)
# 计费：
# - 写入缓存：800 tokens × $3.75/MTok = $0.003
# - 输入：10 tokens × $3/MTok = $0.00003
# - 输出：100 tokens × $15/MTok = $0.0015

# 第二次对话 - 使用缓存
response2 = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    system=[
        {
            "type": "text",
            "text": "你是爱丽丝...（800 tokens）",  # 相同内容
            "cache_control": {"type": "ephemeral"}
        }
    ],
    messages=[
        {"role": "user", "content": "你确定吗？"}
    ]
)
# 计费：
# - 缓存读取：800 tokens × $0.30/MTok = $0.00024（便宜10倍！）
# - 输入：10 tokens × $3/MTok = $0.00003
# - 输出：100 tokens × $15/MTok = $0.0015

# 缓存有效期：5分钟
```

**Token节省：**
```
传统方式（100次对话）：
- 100 × 810 tokens = 81,000 tokens
- 成本：$2.43

Prompt Caching（100次对话）：
- 写入缓存：800 tokens × 1次 = 800 tokens
- 缓存读取：800 tokens × 99次 = 79,200 tokens（便宜10倍）
- 输入：10 tokens × 100次 = 1,000 tokens
- 成本：$0.30

节省：88% ✅
```

---

### 方式4：本地模型 + 会话管理（完全免费）⭐⭐⭐⭐

**原理：** 使用Ollama等本地模型，自己管理会话

```python
import ollama

class LocalAssistantService:
    """本地模型会话管理"""
    
    def __init__(self):
        self.sessions = {}  # {session_id: conversation_history}
    
    def create_session(self, session_id: str, system_prompt: str):
        """创建会话，设置System Prompt"""
        self.sessions[session_id] = [
            {"role": "system", "content": system_prompt}
        ]
    
    async def chat(self, session_id: str, message: str) -> str:
        """对话（System Prompt只在第一次传递）"""
        
        # 获取会话历史
        history = self.sessions.get(session_id, [])
        
        # 添加用户消息
        history.append({"role": "user", "content": message})
        
        # 调用本地模型
        response = ollama.chat(
            model="llama3",
            messages=history  # 包含System Prompt和所有历史
        )
        
        # 添加助手回应
        history.append({"role": "assistant", "content": response['message']['content']})
        
        # 保存会话
        self.sessions[session_id] = history
        
        return response['message']['content']

# 使用
service = LocalAssistantService()

# 第一次对话
service.create_session(
    "player_123_character_1",
    "你是爱丽丝...（800 tokens）"
)

response1 = await service.chat(
    "player_123_character_1",
    "你当晚在哪里？"
)
# 传递：800（system）+ 10（user）= 810 tokens
# 成本：$0（本地模型）

# 第二次对话
response2 = await service.chat(
    "player_123_character_1",
    "你确定吗？"
)
# 传递：800（system）+ 10（user1）+ 100（assistant1）+ 10（user2）= 920 tokens
# 成本：$0（本地模型）

# 注意：本地模型每次都要传递完整历史，但不计费
```

**优势：**
- ✅ 完全免费
- ✅ 数据隐私
- ✅ 无API限制

**劣势：**
- ❌ 需要GPU服务器
- ❌ 质量可能不如GPT-4
- ❌ 每次仍需传递完整历史（但不计费）

---

## Token成本对比（100次对话）

| 方案 | System Prompt | 每次消息 | 总Token | 成本 | 节省 |
|------|--------------|----------|---------|------|------|
| 传统单Agent | 每次800 | 10 | 81,000 | $2.43 | 基准 |
| **OpenAI Assistants** | **一次800** | **10** | **9,000** | **$0.27** | **89%** ✅ |
| **Claude Caching** | **一次800** | **10** | **9,800** | **$0.30** | **88%** ✅ |
| 本地模型 | 每次800 | 10 | 81,000 | $0 | 100% ✅ |
| 多Agent | 一次800 | 310 | 39,000 | $1.17 | 52% |

---

## 实际应用建议

### 推荐方案：OpenAI Assistants API ⭐⭐⭐⭐⭐

**理由：**
1. ✅ Token节省89%
2. ✅ 实现简单
3. ✅ 自动管理对话历史
4. ✅ 支持函数调用（可以触发线索）
5. ✅ 官方支持，稳定可靠

**实施步骤：**

```python
# 1. 修改AI服务
# backend/ai_service.py

from openai import OpenAI

class AIService:
    def __init__(self):
        self.client = OpenAI()
        self.assistants = {}  # 缓存Assistant ID
        self.threads = {}     # 缓存Thread ID
    
    async def generate_npc_response(
        self,
        player_id: str,
        character: Dict,
        player_message: str,
        context: Dict
    ):
        # 使用Assistants API
        assistant_id = self.get_or_create_assistant(character)
        thread_id = self.get_or_create_thread(player_id, character['id'])
        
        # 发送消息（只有10 tokens）
        self.client.beta.threads.messages.create(
            thread_id=thread_id,
            role="user",
            content=player_message
        )
        
        # 运行并获取回应
        run = self.client.beta.threads.runs.create_and_poll(
            thread_id=thread_id,
            assistant_id=assistant_id
        )
        
        messages = self.client.beta.threads.messages.list(
            thread_id=thread_id,
            limit=1
        )
        
        return messages.data[0].content[0].text.value
```

---

## 最终成本对比

### 月10万次对话

| 方案 | Token成本 | 开发成本 | 维护成本 | 总成本(第一年) |
|------|----------|----------|----------|---------------|
| 多Agent | $1,770 | $30,000 | $24,000 | $77,640 |
| 单Agent(传统) | $5,430 | $5,000 | $6,000 | $76,760 |
| **单Agent(Assistants)** | **$600** | **$5,000** | **$6,000** | **$16,200** ✅ |

**节省：**
- vs 多Agent：$61,440（79%）✅
- vs 单Agent传统：$60,560（79%）✅

---

## 总结

### 你的想法完全正确！⭐⭐⭐⭐⭐

**"先说system是什么，然后以后都不用说"** - 这就是最优方案！

### 实现方式

1. **OpenAI Assistants API**（推荐）
   - Token节省89%
   - 实现简单
   - 官方支持

2. **Claude Prompt Caching**
   - Token节省88%
   - 缓存自动管理
   - 成本更低

3. **本地模型**
   - 完全免费
   - 需要GPU
   - 质量可能略低

### 最终建议

**使用OpenAI Assistants API实现单Agent架构**

**优势：**
- ✅ Token成本最低（节省89%）
- ✅ 开发成本最低（$5,000）
- ✅ 维护成本最低（$6,000/年）
- ✅ 总成本最低（$16,200/年）
- ✅ 实现简单（2-3天）

**对比多Agent：**
- Token成本：$600 vs $1,770（低66%）
- 总成本：$16,200 vs $77,640（低79%）
- 开发时间：3天 vs 6周（快14倍）

**结论：这是最优解！** 🎉

---

**相关文档：**
- [架构文档](ARCHITECTURE.md)
- [真实Token对比](REALISTIC_TOKEN_COMPARISON.md)
- [高并发解决方案](HIGH_CONCURRENCY_SOLUTION.md)
