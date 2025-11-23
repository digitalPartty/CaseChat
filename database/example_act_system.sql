-- 多幕剧情系统使用示例
-- 假设案件ID为1：一起豪宅谋杀案

-- ============================================
-- 第一幕：案发现场初步调查
-- ============================================
INSERT INTO acts (case_id, act_number, act_name, description, objectives, available_scenes, available_characters, available_clues, narrative_context, time_period)
VALUES (
    1,
    1,
    '案发现场',
    '你刚刚抵达豪宅，尸体还在现场，需要进行初步调查',
    ARRAY['检查尸体', '询问第一发现人', '勘察现场环境'],
    ARRAY['scene_living_room', 'scene_entrance'],
    ARRAY[1, 2], -- 管家和第一发现人
    ARRAY['clue_001', 'clue_002', 'clue_003'],
    '凌晨3点，豪宅主人被发现死在客厅。你是第一个到达的侦探。',
    '案发当天凌晨3:00-5:00'
);

-- ============================================
-- 第二幕：深入调查与访谈
-- ============================================
INSERT INTO acts (case_id, act_number, act_name, description, objectives, available_scenes, available_characters, available_clues, narrative_context, time_period)
VALUES (
    1,
    2,
    '深入调查',
    '初步证据已收集，现在需要深入访谈所有相关人员',
    ARRAY['访谈所有嫌疑人', '寻找动机', '发现矛盾证词'],
    ARRAY['scene_living_room', 'scene_entrance', 'scene_study', 'scene_bedroom'],
    ARRAY[1, 2, 3, 4, 5], -- 所有角色
    ARRAY['clue_004', 'clue_005', 'clue_006', 'clue_007'],
    '天亮了，所有相关人员都已到场。你需要仔细询问每个人的行踪和关系。',
    '案发当天上午8:00-12:00'
);

-- ============================================
-- 第三幕：证据对质与真相揭露
-- ============================================
INSERT INTO acts (case_id, act_number, act_name, description, objectives, available_scenes, available_characters, available_clues, narrative_context, time_period)
VALUES (
    1,
    3,
    '真相大白',
    '所有证据已收集完毕，是时候揭露真相了',
    ARRAY['整理证据链', '指认凶手', '还原案件真相'],
    ARRAY['scene_living_room'], -- 最终对质场景
    ARRAY[1, 2, 3, 4, 5],
    ARRAY['clue_008'], -- 最后的关键证据
    '你召集所有人到客厅，准备揭露真相。',
    '案发当天下午14:00'
);

-- ============================================
-- 幕转换条件
-- ============================================

-- 第一幕 -> 第二幕：收集到3个关键线索
INSERT INTO act_transitions (case_id, from_act_number, to_act_number, transition_type, conditions, trigger_dialogue)
VALUES (
    1,
    1,
    2,
    '条件触发',
    '{
        "clues_found": ["clue_001", "clue_002", "clue_003"],
        "min_characters_talked": 2
    }',
    '初步调查已经完成。天色渐亮，其他相关人员陆续到达现场。是时候进行更深入的调查了。'
);

-- 第二幕 -> 第三幕：发现所有嫌疑人的矛盾点
INSERT INTO act_transitions (case_id, from_act_number, to_act_number, transition_type, conditions, trigger_dialogue)
VALUES (
    1,
    2,
    3,
    '条件触发',
    '{
        "clues_found": ["clue_004", "clue_005", "clue_006"],
        "all_characters_talked": true,
        "contradictions_found": 2
    }',
    '你已经掌握了足够的证据，各种线索在脑海中逐渐串联起来。是时候召集所有人，揭露真相了！'
);

-- ============================================
-- 对话触发器示例
-- ============================================

-- 示例1：与管家对话时，提到"钥匙"会触发线索
INSERT INTO dialogue_triggers (case_id, character_id, act_number, trigger_keywords, trigger_conditions, unlocked_clue_id, response_template, trigger_once, priority)
VALUES (
    1,
    1, -- 管家
    1, -- 第一幕
    ARRAY['钥匙', '门锁', '进入'],
    '{"min_dialogue_count": 2}', -- 至少对话2次后才能触发
    'clue_002',
    '管家犹豫了一下："其实...那天晚上我发现书房的钥匙不见了。我以为是老爷拿走了，但现在想想..."',
    true,
    10
);

-- 示例2：与嫌疑人对话，提到"不在场证明"
INSERT INTO dialogue_triggers (case_id, character_id, act_number, trigger_keywords, trigger_conditions, unlocked_clue_id, response_template, trigger_once, priority)
VALUES (
    1,
    3, -- 某嫌疑人
    2, -- 第二幕
    ARRAY['不在场证明', '当时在哪', '那个时间'],
    '{"clues_owned": ["clue_001"]}', -- 需要先拥有clue_001
    'clue_005',
    '他的眼神闪烁："我...我当时在花园散步。虽然没人看见，但我的手机定位可以证明！"（你获得了新线索：可疑的手机定位记录）',
    true,
    8
);

-- 示例3：在第二幕，询问任何角色关于"遗嘱"
INSERT INTO dialogue_triggers (case_id, character_id, act_number, trigger_keywords, trigger_conditions, unlocked_clue_id, response_template, trigger_once, priority)
VALUES (
    1,
    NULL, -- NULL表示对任何角色都生效
    2,
    ARRAY['遗嘱', '继承', '财产分配'],
    '{}',
    'clue_006',
    '对方的表情变得复杂："遗嘱的事...其实老爷最近刚改过遗嘱。这件事知道的人不多。"',
    true,
    5
);

-- 示例4：多次询问同一个人会触发新线索
INSERT INTO dialogue_triggers (case_id, character_id, act_number, trigger_keywords, trigger_conditions, unlocked_clue_id, response_template, trigger_once, priority)
VALUES (
    1,
    2, -- 第一发现人
    1,
    ARRAY['发现', '看到', '当时情况'],
    '{"dialogue_count_with_character": 3}', -- 与该角色对话3次后
    'clue_003',
    '她终于说出了实话："其实...我当时听到了争吵声。但我不敢说，因为..."（获得新线索：案发前的争吵）',
    true,
    15
);

-- ============================================
-- 使用说明
-- ============================================

/*
游戏流程：

1. 玩家开始游戏时，创建 player_progress 记录，current_act_number = 1

2. 玩家与NPC对话时：
   - 记录到 dialogue_logs
   - 检查 dialogue_triggers 表，看是否匹配关键词和条件
   - 如果触发，将线索ID添加到 player_progress.clues_discovered
   - 返回对应的 response_template

3. 每次玩家行动后，检查 act_transitions：
   - 查询当前幕的转换条件
   - 检查玩家是否满足条件（线索数量、对话次数等）
   - 如果满足，更新 player_progress.current_act_number
   - 显示 trigger_dialogue

4. 根据当前幕，限制玩家可访问的场景和角色：
   - 从 acts 表获取 available_scenes 和 available_characters
   - 只显示当前幕允许的内容

关键设计思路：
- 线索通过对话自然触发，而不是直接给予
- 每一幕有明确的目标和可用资源
- 幕之间的转换基于玩家的探索进度
- 对话触发器可以设置复杂的条件（需要先有某些线索、对话次数等）
*/
