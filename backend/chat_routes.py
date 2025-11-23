from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, Request
from pydantic import BaseModel
from typing import Optional, List
import asyncpg
import os
from ai_service import ai_service

# 根据配置选择 AI 服务
USE_CONTEXT_CACHING = os.getenv("USE_CONTEXT_CACHING", "false").lower() == "true"

if USE_CONTEXT_CACHING:
    from gemini_cache_service import get_gemini_cache_service
    active_ai_service = get_gemini_cache_service()
    print("✅ Using Gemini Context Caching Service")
else:
    active_ai_service = ai_service
    print("✅ Using Standard AI Service")

router = APIRouter(prefix="/chat", tags=["chat"])

class ChatRequest(BaseModel):
    session_id: str
    message: str
    character_id: Optional[int] = None
    scene_id: Optional[int] = None

class ChatResponse(BaseModel):
    response: str
    character_name: Optional[str] = None
    emotion: Optional[str] = None
    new_clues: List[dict] = []
    act_changed: bool = False
    new_act: Optional[dict] = None

@router.post("/message", response_model=ChatResponse)
async def send_message(chat_req: ChatRequest, request: Request):
    """发送聊天消息"""
    
    db_pool = request.app.state.db_pool
    async with db_pool.acquire() as conn:
        # 获取玩家进度
        progress = await conn.fetchrow("""
            SELECT * FROM player_progress WHERE id = $1
        """, int(chat_req.session_id))
        
        if not progress:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # 获取案件信息
        case = await conn.fetchrow("""
            SELECT * FROM cases WHERE id = $1
        """, progress['case_id'])
        
        response_data = {
            "response": "",
            "new_clues": [],
            "act_changed": False
        }
        
        # 如果是与角色对话
        if chat_req.character_id:
            # 获取角色信息
            character = await conn.fetchrow("""
                SELECT * FROM characters WHERE id = $1
            """, chat_req.character_id)
            
            if not character:
                raise HTTPException(status_code=404, detail="Character not found")
            
            # 获取已发现的线索
            discovered_clues = await conn.fetch("""
                SELECT clue_name as name FROM clues 
                WHERE clue_id = ANY($1::varchar[])
            """, progress['clues_discovered'])
            
            clue_names = [clue['name'] for clue in discovered_clues]
            
            # 获取对话历史（最近10条）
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
            """, progress['player_id'], progress['case_id'])
            
            # 反转顺序（从旧到新）
            dialogue_history = list(reversed([dict(d) for d in dialogue_history]))
            
            # 获取对话触发器（包括角色特定的和通用的）
            triggers = await conn.fetch("""
                SELECT * FROM dialogue_triggers
                WHERE (character_id = $1 OR character_id IS NULL) 
                AND act_number = $2
            """, chat_req.character_id, progress['current_act_number'])
            
            # 获取当前幕信息
            current_act = await conn.fetchrow("""
                SELECT * FROM acts
                WHERE case_id = $1 AND act_number = $2
            """, progress['case_id'], progress['current_act_number'])
            
            # 使用AI生成回应
            context = {
                "act_name": current_act['act_name'] if current_act else f"第{progress['current_act_number']}幕",
                "narrative_context": current_act['narrative_context'] if current_act else "",
                "case_title": case['title'],
                "player_id": progress['player_id']  # 添加 player_id 用于会话管理
            }
            
            # 根据配置选择服务
            if USE_CONTEXT_CACHING:
                ai_response = await active_ai_service.generate_npc_response(
                    character=dict(character),
                    player_message=chat_req.message,
                    context=context,
                    discovered_clues=clue_names,
                    dialogue_history=dialogue_history,
                    case_info=dict(case)  # Gemini Caching 需要案件信息
                )
            else:
                ai_response = await active_ai_service.generate_npc_response(
                    character=dict(character),
                    player_message=chat_req.message,
                    context=context,
                    discovered_clues=clue_names,
                    dialogue_history=dialogue_history
                )
            
            response_data["response"] = ai_response["response"]
            response_data["character_name"] = character['name']
            response_data["emotion"] = ai_response.get("emotion", "平静")
            
            # 检查是否触发新线索
            triggered_clue_id = await active_ai_service.check_dialogue_triggers(
                player_message=chat_req.message,
                triggers=[dict(t) for t in triggers],
                discovered_clues=progress['clues_discovered']
            )
            
            if triggered_clue_id:
                # 添加新线索
                clue = await conn.fetchrow("""
                    SELECT * FROM clues WHERE clue_id = $1
                """, triggered_clue_id)
                
                if clue:
                    # 更新玩家进度
                    new_clues = list(progress['clues_discovered'])
                    if triggered_clue_id not in new_clues:
                        new_clues.append(triggered_clue_id)
                        
                        await conn.execute("""
                            UPDATE player_progress
                            SET clues_discovered = $1
                            WHERE id = $2
                        """, new_clues, int(chat_req.session_id))
                        
                        # 映射数据库字段到前端字段
                        clue_data = {
                            "clue_id": clue['clue_id'],
                            "name": clue['clue_name'],
                            "description": clue['description'],
                            "clue_type": clue['clue_type'],
                            "importance": clue['importance_level'],
                            "related_characters": clue.get('related_characters', [])
                        }
                        response_data["new_clues"].append(clue_data)
                        response_data["response"] += f"\n\n💡 你发现了新线索：{clue['clue_name']}"
            
            # 更新对话角色列表
            characters_met = list(progress['characters_met'])
            if chat_req.character_id not in characters_met:
                characters_met.append(chat_req.character_id)
                await conn.execute("""
                    UPDATE player_progress
                    SET characters_met = $1
                    WHERE id = $2
                """, characters_met, int(chat_req.session_id))
        
        # 如果是场景调查
        elif chat_req.scene_id:
            scene = await conn.fetchrow("""
                SELECT * FROM scenes WHERE id = $1
            """, chat_req.scene_id)
            
            if not scene:
                raise HTTPException(status_code=404, detail="Scene not found")
            
            response_data["response"] = f"你仔细调查了{scene['scene_name']}。{scene['description']}"
            
            # 场景调查也可以触发线索
            triggers = await conn.fetch("""
                SELECT * FROM dialogue_triggers
                WHERE character_id IS NULL AND act_number = $1
            """, progress['current_act_number'])
            
            triggered_clue_id = await active_ai_service.check_dialogue_triggers(
                player_message=chat_req.message,
                triggers=[dict(t) for t in triggers],
                discovered_clues=progress['clues_discovered']
            )
            
            if triggered_clue_id:
                clue = await conn.fetchrow("""
                    SELECT * FROM clues WHERE clue_id = $1
                """, triggered_clue_id)
                
                if clue:
                    new_clues = list(progress['clues_discovered'])
                    if triggered_clue_id not in new_clues:
                        new_clues.append(triggered_clue_id)
                        
                        await conn.execute("""
                            UPDATE player_progress
                            SET clues_discovered = $1
                            WHERE id = $2
                        """, new_clues, int(chat_req.session_id))
                        
                        response_data["new_clues"].append(dict(clue))
                        response_data["response"] += f"\n\n💡 你发现了新线索：{clue['clue_name']}"
        
        # 记录对话
        await conn.execute("""
            INSERT INTO dialogue_logs (player_id, case_id, character_id, player_message, npc_response)
            VALUES ($1, $2, $3, $4, $5)
        """, progress['player_id'], progress['case_id'], chat_req.character_id, chat_req.message, response_data["response"])
        
        # 检查是否应该转换幕
        act_changed = await check_act_transition(conn, int(chat_req.session_id), progress)
        if act_changed:
            new_act = await conn.fetchrow("""
                SELECT * FROM acts 
                WHERE case_id = $1 AND act_number = $2
            """, progress['case_id'], progress['current_act_number'] + 1)
            
            if new_act:
                await conn.execute("""
                    UPDATE player_progress
                    SET current_act_number = $1
                    WHERE id = $2
                """, new_act['act_number'], int(chat_req.session_id))
                
                response_data["act_changed"] = True
                response_data["new_act"] = dict(new_act)
        
        return response_data

async def check_act_transition(conn, session_id: int, progress) -> bool:
    """检查是否满足幕转换条件"""
    
    # 获取转换条件
    transition = await conn.fetchrow("""
        SELECT * FROM act_transitions
        WHERE case_id = $1 AND from_act_number = $2
    """, progress['case_id'], progress['current_act_number'])
    
    if not transition:
        return False
    
    conditions = transition['conditions']
    
    # 如果conditions是字符串，解析为JSON
    if isinstance(conditions, str):
        import json
        conditions = json.loads(conditions)
    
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
    
    return True

@router.get("/hint/{session_id}")
async def get_hint(session_id: str, request: Request):
    """获取提示"""
    
    db_pool = request.app.state.db_pool
    async with db_pool.acquire() as conn:
        progress = await conn.fetchrow("""
            SELECT * FROM player_progress WHERE id = $1
        """, int(session_id))
        
        if not progress:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # 获取案件信息
        case = await conn.fetchrow("""
            SELECT * FROM cases WHERE id = $1
        """, progress['case_id'])
        
        # 获取当前幕的未发现线索
        act = await conn.fetchrow("""
            SELECT * FROM acts 
            WHERE case_id = $1 AND act_number = $2
        """, progress['case_id'], progress['current_act_number'])
        
        available_clues = act['available_clues']
        discovered = progress['clues_discovered']
        undiscovered_ids = [c for c in available_clues if c not in discovered]
        
        undiscovered_clues = await conn.fetch("""
            SELECT * FROM clues WHERE clue_id = ANY($1::varchar[])
            ORDER BY importance_level DESC
        """, undiscovered_ids)
        
        # 生成提示
        hint = await ai_service.generate_hint(
            case_info=dict(case),
            progress=dict(progress),
            undiscovered_clues=[dict(c) for c in undiscovered_clues]
        )
        
        return {"hint": hint}
