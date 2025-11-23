-- 修复幕转换条件

-- 第一幕到第二幕：只需要2条线索和2个角色对话
UPDATE act_transitions 
SET conditions = '{"clues_found": ["clue_001", "clue_002"], "min_characters_talked": 2}'::jsonb
WHERE case_id = 2 AND from_act_number = 1;

-- 第二幕到第三幕：需要关键线索
UPDATE act_transitions 
SET conditions = '{"clues_found": ["clue_005", "clue_006"], "min_characters_talked": 3}'::jsonb
WHERE case_id = 2 AND from_act_number = 2;
