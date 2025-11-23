# 🎮 游戏流程与System Prompt使用方案

## 你的游戏流程分析

### 当前游戏流程

```
1. 玩家开始游戏
   ↓
2. 选择案件
   ↓
3. 进入第一幕
   ↓
4. 与角色对话（爱丽丝）
   - 第1次对话："你当晚在哪里？"
   - 第2次对话："你确定吗？"
   - 第3次对话："我有证据"
   ↓
5. 切换角色对话（爱德华）
   - 第1次对话："你当晚在哪里？"
   - 第2次对话："你在撒谎"
   ↓
6. 再次与爱丽丝对话
   - 第4次对话："爱德华说..."
   ↓
7. 收集足够线索，进入第二幕
   ↓
8. 继续与各角色对话...
```

### 关键特点

1. **多个角色** - 10个角色（爱丽丝、爱德华、管家等）
2. **多轮对话** - 每个角色可能对话10-20次
3. **角色切换** - 玩家会在不同角色间切换
4. **需要记忆** - 每个角色要记住之前的对话
5. **上下文感知** - AI需要知道玩家已发现的线索

---

## System Prompt使用策略

### 方案对比

| 方案 | System Prompt设置 | 适用场景 | Token成本 | 推荐度 |
|------|------------------|---------|----------|--------|
| **方案1：Gemini Caching** | 每个角色一次 | 生产环境 | 最低 | ⭐⭐⭐⭐⭐ |
| 方案2：OpenAI Assistants | 每个角色一次 | 生产环境 | 低 | ⭐⭐⭐⭐⭐ |
| 方案3：自己管理会话 | 每次都传 | 开发/测试 | 中 | ⭐⭐⭐ |
| 方案4：传统方式 | 每次都传 | 简单场景 | 高 | ⭐⭐ |

---

## 推荐方案：Gemini Context Caching ⭐⭐⭐⭐⭐

### 工作流程

```
游戏开始
  ↓
为每个角色创建缓存（只需一次）
  ├─ 爱丽丝的缓存（800 tokens）
  ├─ 爱德华的缓存（800 tokens）
  ├─ 管家的缓存（800 tokens）
  └─ ...
  ↓
玩家与爱丽丝对话
  ├─ 第1次：使用缓存 + 消息（10 tokens）
  ├─ 第2次：使用缓存 + 消息（10 tokens）
  └─ 第3次：使用缓存 + 消息（10 tokens）
  ↓
玩家切换到爱德华
  ├─ 第1次：使用缓存 + 消息（10 tokens）
  └─ 第2次：使用缓存 + 消息（10 tokens）
  ↓
玩家再次与爱丽丝对话
  └─ 第4次：使用缓存 + 消息（10 tokens）
      ↓
      自动包含之前的对话历史！✅
```

### 详细实现

```python
# backend/gemini_cache_service.py

import google.generativeai as genai
from datetime import timedelta, datetime
from typing import Dict, Optional

class GeminiCacheService:
    """Gemini Context Caching服务"""
    
    def __init__(self):
        genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))
        self.character_caches = {}  # {character_id: cache}
        self.chat_sessions = {}     # {(player_id, character_id): chat_session}
    
    def get_or_create_character_cache(self, character: Dict):
        """
        为角色创建缓存（只需一次）
        
        缓存内容：
        - 角色基本信息
        - 完整背景
        - 性格特点
        - 秘密
        - 是否凶手
        """
        character_id = character['id']
        
        # 检查缓存是否存在且未过期
        if character_id in self.character_caches:
            cache = self.character_caches[character_id]
            if cache.expire_time > datetime.now():
                return cache
        
        # 创建新缓存
        system_instruction = f"""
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

说话风格：
{character['dialogue_style']['tone']}
常用语：{', '.join(character['dialogue_style']['example_phrases'])}

角色扮演要求：
1. 保持角色一致性，记住所有对话历史
2. 如果玩家重复问题，要表现出不耐烦
3. 如果玩家掌握了新线索，你的态度可能会改变
4. 如果是凶手，要撒谎但留破绽
5. 回答长度50-150字
"""
        
        cache = genai.caching.CachedContent.create(
            model='gemini-1.5-pro-002',
            system_instruction=system_instruction,
            ttl=timedelta(hours=1)  # 缓存1小时
        )
        
        self.character_caches[character_id] = cache
        print(f"✓ 为角色 {character['name']} 创建缓存")
        
        return cache
    
    def get_or_create_chat_session(
        self, 
        player_id: str, 
        character_id: int,
        cache
    ):
        """
        为玩家-角色对话创建会话
        
        会话会自动记住所有对话历史
        """
        session_key = (player_id, character_id)
        
        # 如果会话已存在，直接返回
        if session_key in self.chat_sessions:
            return self.chat_sessions[session_key]
        
        # 创建新会话
        model = genai.GenerativeModel.from_cached_content(
            cached_content=cache
        )
        chat_session = model.start_chat(history=[])
        
        self.chat_sessions[session_key] = chat_session
        print(f"✓ 为玩家 {player_id} 与角色 {character_id} 创建会话")
        
        return chat_session
    
    async def generate_npc_response(
        self,
        player_id: str,
        character: Dict,
        player_message: str,
        context: Dict
    ) -> str:
        """
        生成NPC回应
        
        流程：
        1. 获取角色缓存（如果不存在则创建）
        2. 获取对话会话（如果不存在则创建）
        3. 发送消息（只有10 tokens）
        4. 获取回应
        """
        
        # 1. 获取角色缓存
        cache = self.get_or_create_character_cache(character)
        
        # 2. 获取对话会话
        chat_session = self.get_or_create_chat_session(
            player_id, 
            character['id'],
            cache
        )
        
        # 3. 构建消息（包含动态上下文）
        message_with_context = self._build_message_with_context(
            player_message,
            context
        )
        
        # 4. 发送消息并获取回应
        response = chat_session.send_message(message_with_context)
        
        return response.text
    
    def _build_message_with_context(
        self, 
        player_message: str, 
        context: Dict
    ) -> str:
        """
        构建包含动态上下文的消息
        
        动态上下文（每次不同）：
        - 当前幕
        - 已发现的线索
        - 剧情进展
        """
        
        # 构建上下文信息
        context_info = f"""
[当前游戏状态]
- 幕：第{context.get('act_number', 1)}幕 - {context.get('act_name', '')}
- 剧情：{context.get('narrative_context', '')}
- 玩家已发现线索：{', '.join(context.get('discovered_clues', [])[:5])}

[玩家问题]
{player_message}
"""
        
        return context_info
    
    def clear_session(self, player_id: str, character_id: int):
        """清除会话（如果需要重置对话）"""
        session_key = (player_id, character_id)
        if session_key in self.chat_sessions:
            del self.chat_sessions[session_key]
    
    def refresh_cache(self, character_id: int):
        """刷新缓存（如果角色信息更新）"""
        if character_id in self.character_caches:
            del self.character_caches[character_id]
```

### 在chat_routes.py中使用

```python
# backend/chat_routes.py

from gemini_cache_service import GeminiCacheService

# 创建全局服务实例
gemini_service = GeminiCacheService()

@router.post("/message", response_model=ChatResponse)
async def send_message(chat_req: ChatRequest, request: Request):
    """发送聊天消息"""
    
    db_pool = request.app.state.db_pool
    async with db_pool.acquire() as conn:
        # 获取玩家进度
        progress = await conn.fetchrow("""
            SELECT * FROM player_progress WHERE id = $1
        """, int(chat_req.session_id))
        
        # 获取角色信息
        character = await conn.fetchrow("""
            SELECT * FROM characters WHERE id = $1
        """, chat_req.character_id)
        
        # 获取当前幕信息
        current_act = await conn.fetchrow("""
            SELECT * FROM acts
            WHERE case_id = $1 AND act_number = $2
        """, progress['case_id'], progress['current_act_number'])
        
        # 获取已发现的线索
        discovered_clues = await conn.fetch("""
            SELECT clue_name FROM clues 
            WHERE clue_id = ANY($1::varchar[])
        """, progress['clues_discovered'])
        
        clue_names = [clue['clue_name'] for clue in discovered_clues]
        
        # 构建上下文
        context = {
            "act_number": progress['current_act_number'],
            "act_name": current_act['act_name'],
            "narrative_context": current_act['narrative_context'],
            "discovered_clues": clue_names
        }
        
        # 使用Gemini Caching生成回应
        ai_response = await gemini_service.generate_npc_response(
            player_id=progress['player_id'],
            character=dict(character),
            player_message=chat_req.message,
            context=context
        )
        
        # 保存对话记录
        await conn.execute("""
            INSERT INTO dialogue_logs 
            (player_id, case_id, character_id, player_message, npc_response)
            VALUES ($1, $2, $3, $4, $5)
        """, progress['player_id'], progress['case_id'], 
             chat_req.character_id, chat_req.message, ai_response)
        
        return ChatResponse(
            response=ai_response,
            character_name=character['name']
        )
```

---

## 完整游戏流程示例

### 场景：玩家游玩一个案件

```python
# 玩家：player_123
# 案件：case_001
# 角色：10个

# ============================================
# 游戏开始
# ============================================

# 第一次与爱丽丝对话
POST /chat/message
{
    "session_id": "1",
    "character_id": 1,  # 爱丽丝
    "message": "你当晚在哪里？"
}

# 后端处理：
# 1. 检查爱丽丝的缓存 → 不存在
# 2. 创建爱丽丝的缓存（800 tokens）✅
# 3. 创建会话
# 4. 发送消息（10 tokens）
# 5. 返回回应

# Token计费：
# - 缓存存储：800 tokens × $1.00/1M = $0.0008
# - 缓存输入：800 tokens × $0.0125/1M = $0.00001
# - 新输入：10 tokens × $0.125/1M = $0.00000125
# 总计：$0.00081

# ============================================
# 第二次与爱丽丝对话
# ============================================

POST /chat/message
{
    "session_id": "1",
    "character_id": 1,  # 爱丽丝
    "message": "你确定吗？"
}

# 后端处理：
# 1. 检查爱丽丝的缓存 → 存在 ✅
# 2. 检查会话 → 存在 ✅
# 3. 发送消息（10 tokens）
# 4. 返回回应（自动包含第一次对话的历史）

# Token计费：
# - 缓存输入：800 tokens × $0.0125/1M = $0.00001
# - 新输入：10 tokens × $0.125/1M = $0.00000125
# 总计：$0.00001（便宜80倍！）✅

# ============================================
# 切换到爱德华
# ============================================

POST /chat/message
{
    "session_id": "1",
    "character_id": 2,  # 爱德华
    "message": "你当晚在哪里？"
}

# 后端处理：
# 1. 检查爱德华的缓存 → 不存在
# 2. 创建爱德华的缓存（800 tokens）✅
# 3. 创建新会话
# 4. 发送消息（10 tokens）
# 5. 返回回应

# Token计费：
# - 缓存存储：800 tokens × $1.00/1M = $0.0008
# - 缓存输入：800 tokens × $0.0125/1M = $0.00001
# - 新输入：10 tokens × $0.125/1M = $0.00000125
# 总计：$0.00081

# ============================================
# 再次与爱丽丝对话
# ============================================

POST /chat/message
{
    "session_id": "1",
    "character_id": 1,  # 爱丽丝
    "message": "爱德华说你在撒谎"
}

# 后端处理：
# 1. 检查爱丽丝的缓存 → 存在 ✅
# 2. 检查会话 → 存在 ✅
# 3. 发送消息（10 tokens）
# 4. 返回回应（自动包含前2次对话的历史）✅

# Token计费：
# - 缓存输入：800 tokens × $0.0125/1M = $0.00001
# - 新输入：10 tokens × $0.125/1M = $0.00000125
# 总计：$0.00001 ✅

# ============================================
# 总结
# ============================================

# 4次对话，2个角色
# Token成本：$0.00081 + $0.00001 + $0.00081 + $0.00001 = $0.00164

# 如果用传统方式（每次传800 tokens）：
# 4次 × 810 tokens × $0.125/1M = $0.00405

# 节省：60% ✅
```

---

## 关键优势

### 1. 自动记忆对话历史 ✅

```
玩家与爱丽丝的对话：
第1次："你当晚在哪里？"
第2次："你确定吗？"
第3次："我有证据"

Gemini会自动记住所有历史！
不需要你手动管理！
```

### 2. 角色独立记忆 ✅

```
爱丽丝的会话：
- 记住与爱丽丝的所有对话

爱德华的会话：
- 记住与爱德华的所有对话

互不干扰！
```

### 3. 动态上下文更新 ✅

```
每次对话时传递：
- 当前幕
- 已发现的线索
- 剧情进展

这些信息不计入缓存，每次都是新的！
```

### 4. Token成本最低 ✅

```
传统方式：每次810 tokens
Gemini Caching：
- 第1次：810 tokens
- 后续：10 tokens

节省：60-90%
```

---

## 配置和部署

### 环境变量

```bash
# backend/.env

# Gemini配置
GOOGLE_API_KEY=your_google_api_key
AI_MODEL=gemini-1.5-pro-002
USE_CONTEXT_CACHING=true
CACHE_TTL_HOURS=1

# 数据库配置
DATABASE_URL=postgresql://...
```

### 启动流程

```bash
# 1. 安装依赖
pip install google-generativeai

# 2. 启动后端
python backend/main.py

# 3. 启动前端
cd frontend && npm start
```

---

## 监控和优化

### 添加监控端点

```python
# backend/main.py

@app.get("/stats/cache")
async def get_cache_stats():
    """获取缓存统计"""
    return {
        "character_caches": len(gemini_service.character_caches),
        "active_sessions": len(gemini_service.chat_sessions),
        "cache_details": [
            {
                "character_id": char_id,
                "expire_time": cache.expire_time.isoformat()
            }
            for char_id, cache in gemini_service.character_caches.items()
        ]
    }
```

---

## 总结

### 你的游戏应该这样做：

1. **游戏开始时**
   - 不需要预先创建缓存
   - 等玩家第一次与角色对话时再创建

2. **玩家与角色对话时**
   - 第一次：创建缓存（800 tokens）
   - 后续：使用缓存（10 tokens）
   - 自动记住所有对话历史

3. **玩家切换角色时**
   - 新角色：创建新缓存
   - 已对话角色：使用现有缓存

4. **动态信息**
   - 当前幕、线索等信息
   - 每次作为消息的一部分传递
   - 不计入缓存

### 预期效果

**10个角色，每个对话10次，共100次对话：**

```
传统方式：
- 100 × 810 tokens = 81,000 tokens
- 成本：$10.13

Gemini Caching：
- 10个角色 × 800 tokens（缓存）= 8,000 tokens
- 100次 × 10 tokens（消息）= 1,000 tokens
- 总计：9,000 tokens
- 成本：$1.13

节省：89% ✅
```

---

**实施时间：** 2-3天  
**难度：** 中等  
**推荐度：** ⭐⭐⭐⭐⭐

这就是最优方案！🎉
