"""
Gemini Context Caching Service
使用 Google Gemini 的 Context Caching 功能来优化 Token 使用
"""

import google.generativeai as genai
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

class GeminiCacheService:
    def __init__(self):
        """初始化 Gemini Caching 服务"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        
        # 使用支持 Context Caching 的模型
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-pro-002")
        
        # 缓存管理
        self.character_caches = {}  # {character_id: cache_object}
        self.chat_sessions = {}     # {(player_id, character_id): chat_session}
        
        # 缓存配置
        self.cache_ttl_minutes = int(os.getenv("CACHE_TTL_MINUTES", "60"))  # 缓存有效期
        
    def _build_character_system_instruction(self, character: Dict, case_info: Dict) -> str:
        """构建角色的 System Instruction（将被缓存）"""
        
        # 解析角色背景
        background_info = character.get('background', {})
        if isinstance(background_info, dict):
            background_text = background_info.get('history', '普通背景')
            secrets = background_info.get('secrets', [])
        else:
            background_text = str(background_info)
            secrets = []
        
        # 解析对话风格
        dialogue_style = character.get('dialogue_style', {})
        if isinstance(dialogue_style, dict):
            tone = dialogue_style.get('tone', '自然')
            example_phrases = dialogue_style.get('example_phrases', [])
        else:
            tone = '自然'
            example_phrases = []
        
        # 获取案件信息
        char_case_info = character.get('case_info', {})
        is_killer = char_case_info.get('is_killer', False)
        testimony = char_case_info.get('testimony', '')
        suspicious_points = char_case_info.get('suspicious_points', [])
        
        system_instruction = f"""# 角色扮演指令

你正在扮演侦探游戏《{case_info.get('title', '未知案件')}》中的角色：**{character['name']}**

## 基本信息
- **姓名**：{character['name']}
- **职业**：{character.get('occupation', '未知')}
- **年龄**：{character.get('age', '未知')}
- **性格**：{character.get('personality', '普通')}

## 角色背景
{background_text}

## 说话风格
- **语气**：{tone}
- **常用语**：{', '.join(example_phrases[:5]) if example_phrases else '无特殊用语'}

## 角色秘密
{', '.join(secrets) if secrets else '无特殊秘密'}

## 案件相关
{'⚠️ **你是凶手！** 回答时要隐瞒真相，但可以留下破绽让玩家发现。' if is_killer else '你不是凶手，但要保护自己的秘密。'}

### 你的证词
{testimony}

### 可疑之处
{', '.join(suspicious_points) if suspicious_points else '无明显可疑之处'}

## 角色扮演规则

### 核心原则
1. **保持角色一致性**：始终以第一人称回答，展现角色的性格和情感
2. **记忆连贯性**：记住之前的对话内容，回答要有逻辑连贯性
3. **情感真实性**：根据对话发展展现情感变化（紧张、愤怒、悲伤等）
4. **细节丰富性**：提供具体的细节和描述，让角色更立体

### 对话策略
- 如果玩家**重复问题**：表现出不耐烦或强调之前的回答
- 如果玩家**掌握新线索**：态度可能改变（更紧张、更配合或更防御）
- 如果玩家**质疑你**：根据角色性格反应（辩解、愤怒、冷静等）
- 如果玩家**同情你**：可以透露更多信息，但不要完全暴露秘密

### 回答要求
- **长度**：50-150字
- **格式**：直接回答，不要加"我回答："等前缀
- **语气**：符合角色性格和当前情绪
- **内容**：提供有价值的信息，但保护关键秘密

---

现在，请进入角色，准备回答玩家的问题。记住：你就是 {character['name']}！
"""
        
        return system_instruction
    
    async def get_or_create_character_cache(
        self, 
        character: Dict, 
        case_info: Dict
    ) -> genai.caching.CachedContent:
        """获取或创建角色的缓存"""
        
        character_id = character.get('id')
        
        # 检查是否已有缓存
        if character_id in self.character_caches:
            cache = self.character_caches[character_id]
            
            # 检查缓存是否过期
            try:
                # 尝试获取缓存信息（如果失败说明已过期）
                cache_info = genai.caching.CachedContent.get(cache.name)
                return cache
            except Exception:
                # 缓存已过期，删除引用
                del self.character_caches[character_id]
        
        # 创建新缓存
        system_instruction = self._build_character_system_instruction(character, case_info)
        
        try:
            cache = genai.caching.CachedContent.create(
                model=self.model_name,
                system_instruction=system_instruction,
                ttl=timedelta(minutes=self.cache_ttl_minutes)
            )
            
            # 保存缓存引用
            self.character_caches[character_id] = cache
            
            print(f"✅ Created cache for character: {character['name']} (ID: {character_id})")
            return cache
            
        except Exception as e:
            print(f"❌ Failed to create cache for character {character['name']}: {e}")
            raise
    
    async def generate_npc_response(
        self,
        character: Dict,
        player_message: str,
        context: Dict,
        discovered_clues: List[str],
        dialogue_history: List[Dict] = None,
        case_info: Dict = None
    ) -> Dict:
        """生成 NPC 回应（使用 Context Caching）"""
        
        try:
            # 获取或创建角色缓存
            cache = await self.get_or_create_character_cache(character, case_info or {})
            
            # 创建使用缓存的模型
            model = genai.GenerativeModel.from_cached_content(cached_content=cache)
            
            # 构建会话 key
            player_id = context.get('player_id', 'unknown')
            character_id = character.get('id')
            session_key = (player_id, character_id)
            
            # 获取或创建聊天会话
            if session_key not in self.chat_sessions:
                self.chat_sessions[session_key] = model.start_chat(history=[])
            
            chat = self.chat_sessions[session_key]
            
            # 构建动态上下文（不缓存的部分）
            clues_context = ""
            if discovered_clues:
                clues_context = f"\n\n**玩家已发现的线索**：{', '.join(discovered_clues[:5])}"
                if len(discovered_clues) > 5:
                    clues_context += f"（还有 {len(discovered_clues) - 5} 条线索）"
            
            # 构建当前场景信息
            scene_context = f"""
---
**当前场景**
- 幕：{context.get('act_name', '调查中')}
- 剧情：{context.get('narrative_context', '')}
{clues_context}
---
"""
            
            # 组合完整的用户消息
            full_message = f"{scene_context}\n**玩家问**：{player_message}"
            
            # 发送消息并获取回应
            response = chat.send_message(full_message)
            content = response.text.strip()
            
            return {
                "response": content,
                "emotion": "平静",  # 可以后续用 AI 分析情感
                "should_trigger_clue": None
            }
            
        except Exception as e:
            print(f"❌ Gemini API error: {e}")
            # 降级到默认回应
            return {
                "response": f"（{character['name']}沉默地看着你，似乎在思考如何回答）抱歉，我现在不太方便回答这个问题。",
                "emotion": "平静",
                "should_trigger_clue": None
            }
    
    async def check_dialogue_triggers(
        self,
        player_message: str,
        triggers: List[Dict],
        discovered_clues: List[str]
    ) -> Optional[str]:
        """检查对话是否触发线索（使用简单的关键词匹配）"""
        
        # 过滤掉已发现的线索
        available_triggers = [
            t for t in triggers 
            if t.get('unlocked_clue_id') not in discovered_clues
        ]
        
        if not available_triggers:
            return None
        
        # 按优先级排序
        sorted_triggers = sorted(available_triggers, key=lambda x: x.get('priority', 0), reverse=True)
        
        # 简单关键词匹配
        message_lower = player_message.lower()
        for trigger in sorted_triggers:
            keywords = trigger.get('trigger_keywords', [])
            for keyword in keywords:
                if keyword.lower() in message_lower:
                    return trigger.get('unlocked_clue_id')
        
        return None
    
    def clear_character_cache(self, character_id: int):
        """清除特定角色的缓存"""
        if character_id in self.character_caches:
            try:
                cache = self.character_caches[character_id]
                cache.delete()
            except Exception as e:
                print(f"Failed to delete cache for character {character_id}: {e}")
            finally:
                del self.character_caches[character_id]
        
        # 清除相关的聊天会话
        keys_to_remove = [k for k in self.chat_sessions.keys() if k[1] == character_id]
        for key in keys_to_remove:
            del self.chat_sessions[key]
    
    def clear_all_caches(self):
        """清除所有缓存"""
        for character_id in list(self.character_caches.keys()):
            self.clear_character_cache(character_id)
        
        self.chat_sessions.clear()
        print("✅ All caches cleared")

# 全局服务实例
gemini_cache_service = None

def get_gemini_cache_service() -> GeminiCacheService:
    """获取 Gemini Cache 服务实例（单例模式）"""
    global gemini_cache_service
    
    if gemini_cache_service is None:
        gemini_cache_service = GeminiCacheService()
    
    return gemini_cache_service
