from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import asyncpg
import os
from dotenv import load_dotenv
from chat_routes import router as chat_router

load_dotenv()

app = FastAPI(title="AI Detective Game API")

# 包含聊天路由
app.include_router(chat_router)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据库连接池
db_pool = None

@app.on_event("startup")
async def startup():
    global db_pool
    db_pool = await asyncpg.create_pool(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 5432)),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "detective_game")
    )
    app.state.db_pool = db_pool

@app.on_event("shutdown")
async def shutdown():
    await db_pool.close()

# Pydantic模型
class GameStart(BaseModel):
    player_name: str
    case_id: int

class ChatMessage(BaseModel):
    session_id: str
    message: str
    character_id: Optional[int] = None

class ClueResponse(BaseModel):
    clue_id: int
    name: str
    description: str
    clue_type: str
    importance: int

class ActInfo(BaseModel):
    act_number: int
    act_name: str
    description: str
    objectives: List[str]

# API路由
@app.get("/")
async def root():
    return {"message": "AI Detective Game API"}

@app.get("/cases")
async def get_cases():
    """获取所有可用案件"""
    async with db_pool.acquire() as conn:
        cases = await conn.fetch("""
            SELECT id as case_id, title, description, difficulty, estimated_playtime as estimated_time
            FROM cases
            WHERE is_active = true
            ORDER BY id
        """)
        return [dict(case) for case in cases]

@app.post("/game/start")
async def start_game(game_start: GameStart):
    """开始新游戏"""
    async with db_pool.acquire() as conn:
        # 创建或重置玩家进度（使用 ON CONFLICT 处理重复）
        player_id = game_start.player_name
        session_id = await conn.fetchval("""
            INSERT INTO player_progress (player_id, case_id, current_act_number, clues_discovered, characters_met)
            VALUES ($1, $2, 1, '{}', '{}')
            ON CONFLICT (player_id, case_id) 
            DO UPDATE SET 
                current_act_number = 1,
                clues_discovered = '{}',
                characters_met = '{}',
                started_at = CURRENT_TIMESTAMP,
                last_played_at = CURRENT_TIMESTAMP
            RETURNING id
        """, player_id, game_start.case_id)
        
        # 获取第一幕信息
        act = await conn.fetchrow("""
            SELECT act_number, act_name, description, objectives
            FROM acts
            WHERE case_id = $1 AND act_number = 1
        """, game_start.case_id)
        
        return {
            "session_id": str(session_id),
            "case_id": game_start.case_id,
            "current_act": dict(act)
        }

@app.get("/game/{session_id}/progress")
async def get_progress(session_id: str):
    """获取游戏进度"""
    async with db_pool.acquire() as conn:
        progress = await conn.fetchrow("""
            SELECT 
                pp.id as session_id,
                pp.case_id,
                pp.current_act_number,
                pp.clues_discovered,
                pp.characters_met,
                pp.started_at,
                c.title as case_title,
                c.background as case_background,
                a.act_name,
                a.description as act_description,
                a.objectives,
                a.time_period,
                a.narrative_context
            FROM player_progress pp
            JOIN cases c ON pp.case_id = c.id
            JOIN acts a ON pp.case_id = a.case_id AND pp.current_act_number = a.act_number
            WHERE pp.id = $1
        """, int(session_id))
        
        if not progress:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return dict(progress)

@app.get("/game/{session_id}/clues")
async def get_discovered_clues(session_id: str):
    """获取已发现的线索"""
    async with db_pool.acquire() as conn:
        progress = await conn.fetchrow("""
            SELECT clues_discovered FROM player_progress WHERE id = $1
        """, int(session_id))
        
        if not progress:
            raise HTTPException(status_code=404, detail="Session not found")
        
        clue_ids = progress['clues_discovered']
        if not clue_ids:
            return []
        
        clues = await conn.fetch("""
            SELECT clue_id, clue_name as name, description, clue_type, importance_level as importance, related_characters
            FROM clues
            WHERE clue_id = ANY($1::varchar[])
        """, clue_ids)
        
        return [dict(clue) for clue in clues]

@app.get("/characters/{case_id}")
async def get_characters(case_id: int, act_number: Optional[int] = None):
    """获取案件中的角色"""
    async with db_pool.acquire() as conn:
        if act_number:
            characters = await conn.fetch("""
                SELECT c.id as character_id, c.name, c.age, c.occupation, c.personality
                FROM characters c
                JOIN acts a ON c.case_id = a.case_id
                WHERE c.case_id = $1 
                AND c.id = ANY(a.available_characters)
                AND a.act_number = $2
            """, case_id, act_number)
        else:
            characters = await conn.fetch("""
                SELECT id as character_id, name, age, occupation, personality
                FROM characters
                WHERE case_id = $1
            """, case_id)
        
        return [dict(char) for char in characters]

@app.get("/scenes/{case_id}")
async def get_scenes(case_id: int, act_number: Optional[int] = None):
    """获取场景"""
    async with db_pool.acquire() as conn:
        if act_number:
            scenes = await conn.fetch("""
                SELECT s.id as scene_id, s.scene_name as name, s.description
                FROM scenes s
                JOIN acts a ON s.case_id = a.case_id
                WHERE s.case_id = $1
                AND s.scene_id = ANY(a.available_scenes)
                AND a.act_number = $2
            """, case_id, act_number)
        else:
            scenes = await conn.fetch("""
                SELECT id as scene_id, scene_name as name, description
                FROM scenes
                WHERE case_id = $1
            """, case_id)
        
        return [dict(scene) for scene in scenes]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
