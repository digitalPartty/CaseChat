// AI故事生成系统 - 自动生成多幕剧情

class StoryGenerator {
    constructor(db, aiClient) {
        this.db = db;
        this.ai = aiClient; // 你的AI客户端（如OpenAI、Claude等）
    }

    // 主函数：生成完整案件
    async generateCompleteCase(params) {
        const { worldbookId, theme, difficulty, actCount = 3 } = params;
        
        console.log('开始生成案件...');
        
        // 1. 生成案件基础信息
        const caseData = await this.generateCaseBasics(worldbookId, theme, difficulty);
        const caseId = await this.saveCaseToDb(caseData);
        
        // 2. 生成角色
        const characters = await this.generateCharacters(caseId, caseData);
        const characterIds = await this.saveCharactersToDb(caseId, characters);
        
        // 3. 生成场景
        const scenes = await this.generateScenes(caseId, caseData, characters);
        await this.saveScenesToDb(caseId, scenes);
        
        // 4. 生成线索
        const clues = await this.generateClues(caseId, caseData, characters);
        await this.saveCluesToDb(caseId, clues);
        
        // 5. 生成多幕结构
        const acts = await this.generateActs(caseId, caseData, actCount, characters, clues, scenes);
        await this.saveActsToDb(caseId, acts);
        
        // 6. 生成幕转换条件
        const transitions = await this.generateActTransitions(caseId, acts, clues);
        await this.saveTransitionsToDb(caseId, transitions);
        
        // 7. 生成对话触发器
        const triggers = await this.generateDialogueTriggers(caseId, acts, characters, clues);
        await this.saveTriggersToDb(caseId, triggers);
        
        console.log('案件生成完成！');
        
        return {
            caseId,
            case: caseData,
            characters,
            scenes,
            clues,
            acts,
            transitions,
            triggers
        };
    }

    // 生成案件基础信息
    async generateCaseBasics(worldbookId, theme, difficulty) {
        const prompt = `
你是一个侦探游戏案件设计师。请生成一个${difficulty}难度的${theme}主题案件。

要求：
1. 案件要有清晰的真相和完整的时间线
2. 要有多个嫌疑人和复杂的人物关系
3. 证据链要合理且有逻辑
4. 适合分成3幕进行调查

请以JSON格式返回：
{
    "title": "案件标题",
    "description": "案件简介",
    "case_type": "案件类型（如谋杀、盗窃等）",
    "estimated_playtime": 预计游戏时长（分钟）,
    "background": "详细背景故事",
    "truth": {
        "killer": "凶手姓名",
        "motive": "作案动机",
        "method": "作案手法",
        "timeline": "作案时间线"
    },
    "timeline": [
        {"time": "时间点", "event": "事件描述", "participants": ["参与者"]}
    ],
    "evidence_chains": {
        "chain_1": {
            "name": "证据链名称",
            "clues": ["线索1", "线索2"],
            "conclusion": "结论"
        }
    }
}
`;

        const response = await this.ai.generate(prompt);
        return JSON.parse(response);
    }

    // 生成角色
    async generateCharacters(caseId, caseData) {
        const prompt = `
基于以下案件信息，生成5-7个角色（包括受害者、凶手、嫌疑人、证人）：

案件：${caseData.title}
背景：${caseData.background}
真相：${JSON.stringify(caseData.truth)}

要求：
1. 每个角色要有清晰的动机和秘密
2. 角色之间要有复杂的关系网
3. 至少3个角色有作案嫌疑
4. 每个角色的证词要有真有假

返回JSON数组：
[
    {
        "name": "姓名",
        "age": 年龄,
        "gender": "性别",
        "occupation": "职业",
        "relationship_to_victim": "与受害者的关系",
        "social_status": "社会地位",
        "appearance": "外貌描述",
        "personality": "性格特点",
        "background": {
            "history": "个人背景",
            "secrets": ["秘密1", "秘密2"],
            "motive": "可能的动机"
        },
        "case_info": {
            "alibi": "不在场证明",
            "testimony": "证词",
            "suspicious_points": ["可疑点1", "可疑点2"],
            "is_killer": true/false
        },
        "dialogue_style": {
            "tone": "说话语气",
            "characteristics": ["特点1", "特点2"],
            "example_phrases": ["常用语1", "常用语2"]
        },
        "knowledge_graph": {
            "knows_about": ["知道的事情"],
            "will_reveal_when": ["在什么条件下会透露信息"]
        }
    }
]
`;

        const response = await this.ai.generate(prompt);
        return JSON.parse(response);
    }

    // 生成线索
    async generateClues(caseId, caseData, characters) {
        const prompt = `
基于案件和角色信息，生成15-20个线索，分为关键、重要、一般三个等级。

案件：${caseData.title}
角色：${characters.map(c => c.name).join(', ')}

要求：
1. 线索要能串联成证据链
2. 有些线索是红鲱鱼（误导性）
3. 关键线索需要特定条件才能发现
4. 线索之间要有矛盾和印证关系

返回JSON数组：
[
    {
        "clue_id": "clue_001",
        "clue_name": "线索名称",
        "clue_type": "物证/证言/书面证据/环境证据",
        "description": "详细描述",
        "location_found": "发现地点",
        "discovery_method": "发现方式",
        "importance_level": "关键/重要/一般",
        "reliability": "高/中/低",
        "related_characters": ["角色名"],
        "related_evidence_chains": ["证据链ID"],
        "contradictions": ["与哪些线索矛盾"],
        "is_hidden": true/false,
        "unlock_conditions": "解锁条件描述"
    }
]
`;

        const response = await this.ai.generate(prompt);
        return JSON.parse(response);
    }

    // 生成多幕结构
    async generateActs(caseId, caseData, actCount, characters, clues, scenes) {
        const prompt = `
为案件设计${actCount}幕剧情结构。

案件：${caseData.title}
角色数：${characters.length}
线索数：${clues.length}

要求：
1. 第一幕：初步调查，收集基础线索
2. 第二幕：深入访谈，发现矛盾和秘密
3. 第三幕：证据对质，揭露真相
4. 每一幕要有明确的目标和可用资源

返回JSON数组：
[
    {
        "act_number": 1,
        "act_name": "幕名称",
        "description": "幕描述",
        "objectives": ["目标1", "目标2"],
        "available_scenes": ["scene_001", "scene_002"],
        "available_characters": ["角色名1", "角色名2"],
        "available_clues": ["clue_001", "clue_002"],
        "narrative_context": "剧情背景描述",
        "time_period": "时间段"
    }
]
`;

        const response = await this.ai.generate(prompt);
        return JSON.parse(response);
    }

    // 生成幕转换条件
    async generateActTransitions(caseId, acts, clues) {
        const prompt = `
为每一幕之间设计转换条件。

幕数：${acts.length}
线索：${clues.map(c => c.clue_id).join(', ')}

要求：
1. 转换条件要合理，不能太简单也不能太难
2. 要考虑线索收集、角色对话、矛盾发现等多个维度
3. 转换时要有过场对话

返回JSON数组：
[
    {
        "from_act_number": 1,
        "to_act_number": 2,
        "transition_type": "条件触发",
        "conditions": {
            "clues_found": ["clue_001", "clue_002"],
            "min_characters_talked": 2
        },
        "trigger_dialogue": "过场对话内容"
    }
]
`;

        const response = await this.ai.generate(prompt);
        return JSON.parse(response);
    }

    // 生成对话触发器（核心功能）
    async generateDialogueTriggers(caseId, acts, characters, clues) {
        const prompt = `
为每个角色和线索设计对话触发器。玩家在对话中提到特定关键词时，会触发新线索。

角色：${characters.map(c => c.name).join(', ')}
线索：${clues.map(c => c.clue_name).join(', ')}

要求：
1. 每个关键线索都要有对话触发方式
2. 关键词要自然，玩家容易想到
3. 有些触发器需要前置条件（如先拥有某个线索）
4. NPC的回应要符合角色性格
5. 设计30-50个触发器，覆盖不同幕和角色

返回JSON数组：
[
    {
        "character_name": "角色名（null表示对所有角色生效）",
        "act_number": 1,
        "trigger_keywords": ["关键词1", "关键词2"],
        "trigger_conditions": {
            "clues_owned": ["clue_001"],
            "min_dialogue_count": 2
        },
        "unlocked_clue_id": "clue_002",
        "response_template": "NPC的回应内容（要包含线索信息）",
        "trigger_once": true,
        "priority": 10
    }
]
`;

        const response = await this.ai.generate(prompt);
        return JSON.parse(response);
    }

    // 生成场景
    async generateScenes(caseId, caseData, characters) {
        const prompt = `
为案件生成5-8个可调查的场景。

案件：${caseData.title}
背景：${caseData.background}

要求：
1. 场景要与案件相关
2. 每个场景要有可调查的物品
3. 场景之间要有连接关系

返回JSON数组：
[
    {
        "scene_id": "scene_001",
        "scene_name": "场景名称",
        "scene_type": "场景类型",
        "description": "详细描述",
        "connected_scenes": ["scene_002"],
        "investigatable_objects": [
            {
                "name": "物品名",
                "description": "描述",
                "clue_id": "关联的线索ID"
            }
        ],
        "npcs_present": ["角色名"],
        "special_events": ["特殊事件"],
        "atmosphere": "氛围描述"
    }
]
`;

        const response = await this.ai.generate(prompt);
        return JSON.parse(response);
    }

    // ============================================
    // 数据库保存方法
    // ============================================

    async saveCaseToDb(caseData) {
        const result = await this.db.query(`
            INSERT INTO cases (
                worldbook_id, title, description, difficulty, case_type,
                estimated_playtime, background, truth, timeline, evidence_chains
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
            RETURNING id
        `, [
            caseData.worldbook_id,
            caseData.title,
            caseData.description,
            caseData.difficulty,
            caseData.case_type,
            caseData.estimated_playtime,
            caseData.background,
            JSON.stringify(caseData.truth),
            JSON.stringify(caseData.timeline),
            JSON.stringify(caseData.evidence_chains)
        ]);
        
        return result.rows[0].id;
    }

    async saveCharactersToDb(caseId, characters) {
        const characterIds = {};
        
        for (const char of characters) {
            const result = await this.db.query(`
                INSERT INTO characters (
                    case_id, name, age, gender, occupation, relationship_to_victim,
                    social_status, appearance, personality, background, case_info,
                    dialogue_style, knowledge_graph
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)
                RETURNING id
            `, [
                caseId, char.name, char.age, char.gender, char.occupation,
                char.relationship_to_victim, char.social_status, char.appearance,
                char.personality, JSON.stringify(char.background),
                JSON.stringify(char.case_info), JSON.stringify(char.dialogue_style),
                JSON.stringify(char.knowledge_graph)
            ]);
            
            characterIds[char.name] = result.rows[0].id;
        }
        
        return characterIds;
    }

    async saveCluesToDb(caseId, clues) {
        for (const clue of clues) {
            await this.db.query(`
                INSERT INTO clues (
                    case_id, clue_id, clue_name, clue_type, description,
                    location_found, discovery_method, importance_level, reliability,
                    related_evidence_chains, contradictions, is_hidden, unlock_conditions
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)
            `, [
                caseId, clue.clue_id, clue.clue_name, clue.clue_type,
                clue.description, clue.location_found, clue.discovery_method,
                clue.importance_level, clue.reliability,
                clue.related_evidence_chains, clue.contradictions,
                clue.is_hidden, clue.unlock_conditions
            ]);
        }
    }

    async saveActsToDb(caseId, acts) {
        for (const act of acts) {
            await this.db.query(`
                INSERT INTO acts (
                    case_id, act_number, act_name, description, objectives,
                    available_scenes, available_clues, narrative_context, time_period
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            `, [
                caseId, act.act_number, act.act_name, act.description,
                act.objectives, act.available_scenes, act.available_clues,
                act.narrative_context, act.time_period
            ]);
        }
    }

    async saveTransitionsToDb(caseId, transitions) {
        for (const trans of transitions) {
            await this.db.query(`
                INSERT INTO act_transitions (
                    case_id, from_act_number, to_act_number, transition_type,
                    conditions, trigger_dialogue
                ) VALUES ($1, $2, $3, $4, $5, $6)
            `, [
                caseId, trans.from_act_number, trans.to_act_number,
                trans.transition_type, JSON.stringify(trans.conditions),
                trans.trigger_dialogue
            ]);
        }
    }

    async saveTriggersToDb(caseId, triggers) {
        for (const trigger of triggers) {
            await this.db.query(`
                INSERT INTO dialogue_triggers (
                    case_id, character_id, act_number, trigger_keywords,
                    trigger_conditions, unlocked_clue_id, response_template,
                    trigger_once, priority
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            `, [
                caseId, trigger.character_id, trigger.act_number,
                trigger.trigger_keywords, JSON.stringify(trigger.trigger_conditions),
                trigger.unlocked_clue_id, trigger.response_template,
                trigger.trigger_once, trigger.priority
            ]);
        }
    }

    async saveScenesToDb(caseId, scenes) {
        for (const scene of scenes) {
            await this.db.query(`
                INSERT INTO scenes (
                    case_id, scene_id, scene_name, scene_type, description,
                    connected_scenes, investigatable_objects, special_events, atmosphere
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            `, [
                caseId, scene.scene_id, scene.scene_name, scene.scene_type,
                scene.description, scene.connected_scenes,
                JSON.stringify(scene.investigatable_objects),
                scene.special_events, scene.atmosphere
            ]);
        }
    }
}

// ============================================
// 使用示例
// ============================================

async function generateStoryExample() {
    const generator = new StoryGenerator(db, aiClient);
    
    // 生成一个完整的案件
    const result = await generator.generateCompleteCase({
        worldbookId: 1,
        theme: '豪宅谋杀',
        difficulty: '中等',
        actCount: 3
    });
    
    console.log('生成的案件ID:', result.caseId);
    console.log('角色数量:', result.characters.length);
    console.log('线索数量:', result.clues.length);
    console.log('对话触发器数量:', result.triggers.length);
}

module.exports = StoryGenerator;
