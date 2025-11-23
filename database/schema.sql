-- AI侦探游戏数据库结构

-- 世界书表
CREATE TABLE worldbooks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    theme VARCHAR(100) NOT NULL,
    difficulty VARCHAR(20) CHECK (difficulty IN ('简单', '中等', '困难')),
    setting_rules JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- 案件表
CREATE TABLE cases (
    id SERIAL PRIMARY KEY,
    worldbook_id INTEGER REFERENCES worldbooks(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    difficulty VARCHAR(20) CHECK (difficulty IN ('简单', '中等', '困难')),
    case_type VARCHAR(50) NOT NULL,
    estimated_playtime INTEGER,
    background TEXT NOT NULL,
    truth JSONB NOT NULL, -- 包含完整的真相信息
    timeline JSONB NOT NULL, -- 完整时间线
    evidence_chains JSONB NOT NULL, -- 证据链结构
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true,
    validation_status VARCHAR(20) DEFAULT 'pending',
    validation_issues TEXT[] DEFAULT '{}'
);

-- 角色表
CREATE TABLE characters (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    age INTEGER,
    gender VARCHAR(10),
    occupation VARCHAR(255),
    relationship_to_victim VARCHAR(255),
    social_status VARCHAR(100),
    appearance TEXT,
    personality TEXT,
    background JSONB NOT NULL,
    case_info JSONB NOT NULL,
    dialogue_style JSONB NOT NULL,
    knowledge_graph JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- 线索表
CREATE TABLE clues (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id) ON DELETE CASCADE,
    clue_id VARCHAR(100) UNIQUE NOT NULL,
    clue_name VARCHAR(255) NOT NULL,
    clue_type VARCHAR(50) CHECK (clue_type IN ('物证', '证言', '书面证据', '环境证据')),
    description TEXT NOT NULL,
    location_found VARCHAR(255),
    discovery_method VARCHAR(100),
    importance_level VARCHAR(20) CHECK (importance_level IN ('关键', '重要', '一般')),
    reliability VARCHAR(10) CHECK (reliability IN ('高', '中', '低')),
    related_characters INTEGER[], -- 角色ID数组
    related_evidence_chains VARCHAR(100)[], -- 证据链ID数组
    contradictions TEXT[],
    additional_info TEXT,
    is_hidden BOOLEAN DEFAULT false,
    unlock_conditions TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 场景表
CREATE TABLE scenes (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id) ON DELETE CASCADE,
    scene_id VARCHAR(100) UNIQUE NOT NULL,
    scene_name VARCHAR(255) NOT NULL,
    scene_type VARCHAR(50),
    description TEXT NOT NULL,
    connected_scenes VARCHAR(100)[], -- 场景ID数组
    investigatable_objects JSONB NOT NULL,
    npcs_present INTEGER[], -- 角色ID数组
    special_events TEXT[],
    access_conditions TEXT,
    atmosphere TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 内容生成日志表
CREATE TABLE generation_logs (
    id SERIAL PRIMARY KEY,
    generation_type VARCHAR(50) NOT NULL, -- worldbook/case/character/clue/scene
    content_id INTEGER NOT NULL,
    generation_params JSONB,
    ai_model VARCHAR(50),
    prompt_tokens INTEGER,
    completion_tokens INTEGER,
    generation_time_ms INTEGER,
    validation_result JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 内容质量评估表
CREATE TABLE quality_assessments (
    id SERIAL PRIMARY KEY,
    content_type VARCHAR(50) NOT NULL,
    content_id INTEGER NOT NULL,
    logic_consistency_score INTEGER CHECK (logic_consistency_score BETWEEN 1 AND 10),
    narrative_quality_score INTEGER CHECK (narrative_quality_score BETWEEN 1 AND 10),
    playability_score INTEGER CHECK (playability_score BETWEEN 1 AND 10),
    issues_found TEXT[],
    improvements_suggested TEXT[],
    overall_rating VARCHAR(20) CHECK (overall_rating IN ('优秀', '良好', '一般', '需要改进')),
    assessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    assessed_by VARCHAR(100)
);

-- 幕（剧情阶段）表
CREATE TABLE acts (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id) ON DELETE CASCADE,
    act_number INTEGER NOT NULL,
    act_name VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    objectives TEXT[] NOT NULL, -- 本幕的目标
    available_scenes VARCHAR(100)[], -- 可访问的场景ID
    available_characters INTEGER[], -- 可对话的角色ID
    available_clues VARCHAR(100)[], -- 可发现的线索ID
    narrative_context TEXT, -- 剧情背景描述
    time_period VARCHAR(100), -- 时间段（如"案发当天上午"）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(case_id, act_number)
);

-- 幕转换条件表
CREATE TABLE act_transitions (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id) ON DELETE CASCADE,
    from_act_number INTEGER NOT NULL,
    to_act_number INTEGER NOT NULL,
    transition_type VARCHAR(50) CHECK (transition_type IN ('自动', '条件触发', '玩家选择')),
    conditions JSONB NOT NULL, -- 触发条件，如 {"clues_found": ["clue_001", "clue_002"], "characters_talked": [1, 2]}
    trigger_dialogue TEXT, -- 触发时的对话/旁白
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(case_id, from_act_number, to_act_number)
);

-- 对话触发器表（用于在对话中触发线索）
CREATE TABLE dialogue_triggers (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id) ON DELETE CASCADE,
    character_id INTEGER REFERENCES characters(id) ON DELETE CASCADE,
    act_number INTEGER, -- 在哪一幕生效（NULL表示所有幕）
    trigger_keywords TEXT[] NOT NULL, -- 触发关键词
    trigger_conditions JSONB, -- 额外条件，如 {"clues_owned": ["clue_001"], "min_dialogue_count": 3}
    unlocked_clue_id VARCHAR(100), -- 解锁的线索ID
    response_template TEXT, -- NPC的回应模板
    trigger_once BOOLEAN DEFAULT true, -- 是否只触发一次
    priority INTEGER DEFAULT 0, -- 优先级（数字越大越优先）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 玩家游戏进度表
CREATE TABLE player_progress (
    id SERIAL PRIMARY KEY,
    player_id VARCHAR(100) NOT NULL, -- 玩家标识
    case_id INTEGER REFERENCES cases(id) ON DELETE CASCADE,
    current_act_number INTEGER NOT NULL DEFAULT 1,
    current_scene_id VARCHAR(100),
    clues_discovered VARCHAR(100)[] DEFAULT '{}',
    characters_met INTEGER[] DEFAULT '{}',
    dialogue_history JSONB DEFAULT '[]', -- 对话历史记录
    triggered_events VARCHAR(100)[] DEFAULT '{}', -- 已触发的事件ID
    game_state JSONB DEFAULT '{}', -- 自定义游戏状态
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed BOOLEAN DEFAULT false,
    UNIQUE(player_id, case_id)
);

-- 对话记录表
CREATE TABLE dialogue_logs (
    id SERIAL PRIMARY KEY,
    player_id VARCHAR(100) NOT NULL,
    case_id INTEGER REFERENCES cases(id) ON DELETE CASCADE,
    character_id INTEGER REFERENCES characters(id),
    act_number INTEGER,
    player_message TEXT NOT NULL,
    npc_response TEXT,
    clues_triggered VARCHAR(100)[], -- 本次对话触发的线索
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX idx_worldbooks_theme ON worldbooks(theme);
CREATE INDEX idx_worldbooks_difficulty ON worldbooks(difficulty);
CREATE INDEX idx_cases_worldbook_id ON cases(worldbook_id);
CREATE INDEX idx_cases_difficulty ON cases(difficulty);
CREATE INDEX idx_characters_case_id ON characters(case_id);
CREATE INDEX idx_clues_case_id ON clues(case_id);
CREATE INDEX idx_clues_clue_type ON clues(clue_type);
CREATE INDEX idx_clues_importance ON clues(importance_level);
CREATE INDEX idx_scenes_case_id ON scenes(case_id);
CREATE INDEX idx_acts_case_id ON acts(case_id);
CREATE INDEX idx_act_transitions_case_id ON act_transitions(case_id);
CREATE INDEX idx_dialogue_triggers_case_id ON dialogue_triggers(case_id);
CREATE INDEX idx_dialogue_triggers_character_id ON dialogue_triggers(character_id);
CREATE INDEX idx_player_progress_player_case ON player_progress(player_id, case_id);
CREATE INDEX idx_dialogue_logs_player_case ON dialogue_logs(player_id, case_id);

-- 创建更新时间触发器
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_worldbooks_updated_at BEFORE UPDATE ON worldbooks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_cases_updated_at BEFORE UPDATE ON cases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_characters_updated_at BEFORE UPDATE ON characters
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_clues_updated_at BEFORE UPDATE ON clues
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_scenes_updated_at BEFORE UPDATE ON scenes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Note: player_progress uses last_played_at instead of updated_at
CREATE OR REPLACE FUNCTION update_last_played_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.last_played_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_player_progress_last_played BEFORE UPDATE ON player_progress
    FOR EACH ROW EXECUTE FUNCTION update_last_played_at_column();