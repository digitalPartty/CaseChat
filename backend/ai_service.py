from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class AIService:
    def __init__(self, provider: str = "openai"):
        """初始化AI服务"""
        self.provider = provider
        
        # 支持自定义 OpenAI 格式的 API（包括 Gemini）
        base_url = os.getenv("OPENAI_BASE_URL")  # 自定义 API 地址
        api_key = os.getenv("OPENAI_API_KEY", "sk-dummy")  # API Key
        model = os.getenv("OPENAI_MODEL", "gpt-4")  # 模型名称
        
        llm_config = {
            "model": model,
            "temperature": 0.7,
            "api_key": api_key,
        }
        
        # 如果设置了自定义 base_url，则使用
        if base_url:
            llm_config["base_url"] = base_url
        
        self.llm = ChatOpenAI(**llm_config)
        
        # 角色记忆缓存（可选，用于提升性能）
        self.character_memories = {}  # {character_id: [recent_dialogues]}
    
    async def generate_npc_response(
        self,
        character: Dict,
        player_message: str,
        context: Dict,
        discovered_clues: List[str],
        dialogue_history: List[Dict] = None
    ) -> Dict:
        """生成NPC回应"""
        
        import json
        
        # 构建角色背景信息
        background_info = character.get('background', {})
        if isinstance(background_info, str):
            try:
                background_info = json.loads(background_info)
            except:
                background_info = {}
        
        if isinstance(background_info, dict):
            background_text = background_info.get('history', '普通背景')
            secrets = background_info.get('secrets', [])
        else:
            background_text = str(background_info)
            secrets = []
        
        # 构建对话风格
        dialogue_style = character.get('dialogue_style', {})
        if isinstance(dialogue_style, str):
            try:
                dialogue_style = json.loads(dialogue_style)
            except:
                dialogue_style = {}
        
        if isinstance(dialogue_style, dict):
            tone = dialogue_style.get('tone', '自然')
            example_phrases = dialogue_style.get('example_phrases', [])
        else:
            tone = '自然'
            example_phrases = []
        
        # 获取案件信息
        case_info = character.get('case_info', {})
        if isinstance(case_info, str):
            try:
                case_info = json.loads(case_info)
            except:
                case_info = {}
        
        if isinstance(case_info, dict):
            is_killer = case_info.get('is_killer', False)
            testimony = case_info.get('testimony', '')
            suspicious_points = case_info.get('suspicious_points', [])
        else:
            is_killer = False
            testimony = ''
            suspicious_points = []
        
        # 构建已发现线索的描述
        clues_context = ""
        if discovered_clues:
            clues_context = f"\n\n玩家已发现的线索：{', '.join(discovered_clues[:5])}"
        
        # 构建对话历史（只保留与该角色的对话）
        history_context = ""
        if dialogue_history and len(dialogue_history) > 0:
            # 过滤出与该角色的对话
            char_dialogues = [
                h for h in dialogue_history 
                if h.get('character_name') == character['name']
            ]
            
            if char_dialogues:
                recent_history = char_dialogues[-3:]  # 最近3轮对话
                history_lines = []
                for h in recent_history:
                    history_lines.append(f"玩家之前问：{h.get('player_message', '')}")
                    history_lines.append(f"你回答：{h.get('npc_response', '')}")
                
                if history_lines:
                    history_context = f"\n\n你与玩家的对话历史：\n" + "\n".join(history_lines)
                    
                    # 缓存到内存（可选，用于快速访问）
                    character_id = character.get('id')
                    if character_id:
                        self.character_memories[character_id] = char_dialogues
        
        system_prompt = f"""你正在扮演侦探游戏中的角色：{character['name']}

基本信息：
- 职业：{character.get('occupation', '未知')}
- 年龄：{character.get('age', '未知')}
- 性格：{character.get('personality', '普通')}
- 背景：{background_text}
- 说话风格：{tone}
- 常用语：{', '.join(example_phrases[:3]) if example_phrases else '无'}

角色秘密：{', '.join(secrets[:2]) if secrets else '无特殊秘密'}
{'⚠️ 你是凶手！回答时要隐瞒真相，但可以留下破绽。' if is_killer else ''}

你的证词：{testimony}

当前场景：
- 幕：{context.get('act_name', '调查中')}
- 剧情：{context.get('narrative_context', '')}
{clues_context}
{history_context}

角色扮演要求：
1. 保持角色一致性，记住之前说过的话
2. 根据对话历史，回答要有连贯性和发展
3. 如果玩家重复问题，要表现出不耐烦或强调之前的回答
4. 如果玩家掌握了新线索，你的态度可能会改变（更紧张或更配合）
5. 用第一人称回答，展现情感和细节
6. 回答长度50-150字
7. 如果是凶手，要撒谎但留破绽

请直接回答玩家的问题，不要加任何前缀或解释。"""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"玩家问：{player_message}")
        ]
        
        try:
            response = await self.llm.ainvoke(messages)
            content = response.content.strip()
        except Exception as e:
            # 如果AI调用失败，返回默认回应
            content = f"（{character['name']}沉默地看着你，似乎在思考如何回答）抱歉，我现在不太方便回答这个问题。"
        
        return {
            "response": content,
            "emotion": "平静",
            "should_trigger_clue": None
        }
    
    async def check_dialogue_triggers(
        self,
        player_message: str,
        triggers: List[Dict],
        discovered_clues: List[str]
    ) -> Optional[str]:
        """使用AI检查对话是否触发线索"""
        
        # 过滤掉已发现的线索
        available_triggers = [
            t for t in triggers 
            if t.get('unlocked_clue_id') not in discovered_clues
        ]
        
        if not available_triggers:
            return None
        
        # 按优先级排序
        sorted_triggers = sorted(available_triggers, key=lambda x: x.get('priority', 0), reverse=True)
        
        # 构建触发器信息给AI判断
        trigger_info = []
        for i, trigger in enumerate(sorted_triggers[:5]):  # 最多检查前5个
            keywords = trigger.get('trigger_keywords', [])
            clue_id = trigger.get('unlocked_clue_id')
            trigger_info.append(f"{i+1}. 线索ID: {clue_id}, 关键词: {', '.join(keywords)}")
        
        prompt = f"""玩家说："{player_message}"

可能触发的线索：
{chr(10).join(trigger_info)}

判断：玩家的问题是否与某个线索的关键词相关？
如果相关，只返回线索ID（如：clue_001）
如果不相关，返回：none

只返回线索ID或none，不要其他内容。"""
        
        try:
            messages = [HumanMessage(content=prompt)]
            response = await self.llm.ainvoke(messages)
            result = response.content.strip().lower()
            
            # 验证返回的是有效的线索ID
            if result != "none" and result.startswith("clue_"):
                # 确认这个线索ID在可用触发器中
                for trigger in sorted_triggers:
                    if trigger.get('unlocked_clue_id') == result:
                        return result
        except Exception as e:
            # AI调用失败，回退到关键词匹配
            print(f"AI trigger check failed: {e}, falling back to keyword matching")
            pass
        
        # 回退方案：简单关键词匹配
        message_lower = player_message.lower()
        for trigger in sorted_triggers:
            keywords = trigger.get('trigger_keywords', [])
            for keyword in keywords:
                if keyword.lower() in message_lower:
                    return trigger.get('unlocked_clue_id')
        
        return None
    
    async def generate_hint(
        self,
        case_info: Dict,
        progress: Dict,
        undiscovered_clues: List[Dict]
    ) -> str:
        """生成提示"""
        
        prompt = f"""玩家在侦探游戏中似乎卡住了，请生成一个微妙的提示。

案件信息：
- 标题：{case_info['title']}
- 当前幕：{progress['act_name']}
- 目标：{case_info.get('objectives', [])}

玩家进度：
- 已发现线索数：{len(progress.get('clues_discovered', []))}
- 已对话角色数：{len(progress.get('characters_met', []))}

未发现的重要线索：
{[clue['name'] for clue in undiscovered_clues[:3]]}

要求：
1. 不要直接告诉答案
2. 给出引导性的建议
3. 提示应该和谁对话或去哪里调查
4. 语气像是侦探的直觉

返回一个简短的提示（50字以内）。
"""
        
        messages = [HumanMessage(content=prompt)]
        response = await self.llm.ainvoke(messages)
        
        return response.content
    
    async def analyze_accusation(
        self,
        accused_character_id: int,
        evidence: List[str],
        case_truth: Dict
    ) -> Dict:
        """分析玩家的指控"""
        
        is_correct = accused_character_id == case_truth.get('killer_id')
        
        prompt = f"""分析玩家的指控是否正确。

玩家指控：角色ID {accused_character_id}
提供的证据：{', '.join(evidence)}
真实凶手ID：{case_truth.get('killer_id')}

结果：{'正确' if is_correct else '错误'}

请生成一段反馈，包括：
1. 判断结果
2. 证据分析
3. 如果错误，给出提示但不直接揭示答案

返回JSON格式：
{{
    "is_correct": {str(is_correct).lower()},
    "feedback": "反馈内容",
    "score": 评分（0-100）
}}
"""
        
        messages = [HumanMessage(content=prompt)]
        response = await self.llm.ainvoke(messages)
        
        import json
        try:
            result = json.loads(response.content)
        except:
            result = {
                "is_correct": is_correct,
                "feedback": response.content,
                "score": 100 if is_correct else 0
            }
        
        return result

# 全局AI服务实例
ai_service = AIService(provider=os.getenv("AI_PROVIDER", "openai"))
