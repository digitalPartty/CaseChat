-- 导入示例案件数据

-- 插入案件
INSERT INTO cases (id, title, description, difficulty, case_type, estimated_playtime, background, truth, timeline, evidence_chains, is_active)
VALUES (
    2,
    'Midnight Manor Murder',
    'A mysterious murder case in a mansion',
    '中等',
    '谋杀案',
    120,
    'A murder occurred in a luxury villa late at night...',
    '{"killer": "butler", "motive": "inheritance", "method": "poison"}'::jsonb,
    '[]'::jsonb,
    '[]'::jsonb,
    true
);

-- 插入角色
INSERT INTO characters (case_id, name, age, gender, occupation, relationship_to_victim, background, case_info, dialogue_style, knowledge_graph)
VALUES 
(2, 'Zhang Butler', 55, 'Male', 'Butler', 'Employee', '{}'::jsonb, '{}'::jsonb, '{}'::jsonb, '{}'::jsonb),
(2, 'Li Secretary', 28, 'Female', 'Secretary', 'Employee', '{}'::jsonb, '{}'::jsonb, '{}'::jsonb, '{}'::jsonb);

-- 插入场景
INSERT INTO scenes (case_id, scene_id, scene_name, description, investigatable_objects)
VALUES
(2, 'scene_living_room', 'Living Room', 'Luxurious living room, crime scene', '[]'::jsonb),
(2, 'scene_bedroom', 'Bedroom', 'Victim bedroom', '[]'::jsonb);

-- 插入线索
INSERT INTO clues (case_id, clue_id, clue_name, clue_type, description, importance_level, reliability)
VALUES
(2, 'clue_wine_glass', 'Wine Glass', '物证', 'A wine glass with red wine', '关键', '高'),
(2, 'clue_note', 'Note', '书面证据', 'A mysterious note', '重要', '高');

-- 插入幕
INSERT INTO acts (case_id, act_number, act_name, description, objectives, available_scenes, available_characters, available_clues)
VALUES
(2, 1, 'Crime Scene', 'Initial investigation', ARRAY['Check scene', 'Question witnesses'], ARRAY['scene_living_room'], ARRAY[1, 2], ARRAY['clue_wine_glass']);
