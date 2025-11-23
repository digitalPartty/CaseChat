// 高级故事生成系统 - 分步生成，支持流式输出和人工干预

class AdvancedStoryGenerator {
    constructor(db, aiClient) {
        this.db = db;
        this.ai = aiClient;
    }

    // ============================================
    // 分步生成流程
    // ============================================

    // 步骤1：生成故事大纲
    async generateOutline(params) {
        const { theme, difficulty, playerPreferences } = params;
        
        const prompt = `
你是侦探游戏设计大师。根据以下要求生成一个案件大纲：

主题：${theme}
难度：${difficulty}
玩家偏好：${JSON.stringify(playerPreferences)}

请生成一个引人入胜的案件大纲，包括：
1. 核心谜团（一句话概括）
2. 受害者背景
3. 3-5个主要嫌疑人的简介
4. 作案动机的可能性
5. 关键转折点
6. 三幕结构概要

返回JSON格式。
`;

        const outline = await this.ai.generate(prompt);
        return JSON.parse(outline);
    }

    // 步骤2：扩展角色细节
    async expandCharacters(outline, caseId) {
        const characters = [];
        
        for (const charOutline of outline.suspects) {
            const prompt = `
基于以下角色概要，生成完整的角色档案：

姓名：${charOutline.name}
概要：${charOutline.brief}
案件背景：${outline.core_mystery}

生成详细的角色信息，包括：
- 完整背景故事
- 性格特征和说话方式
- 与其他角色的关系
- 秘密和动机
- 证词内容（真实和虚假部分）
- 在不同幕中的表现变化

返回JSON格式。
`;
            
            const charDetail = await this.ai.generate(prompt);
            characters.push(JSON.parse(charDetail));
            
            // 实时保存到数据库
            await this.saveCharacterToDb(caseId, JSON.parse(charDetail));
        }
        
        return characters;
    }

    // 步骤3：生成线索网络
    async generateClueNetwork(caseId, outline, characters) {
        const prompt = `
基于案件和角色信息，生成一个线索网络。

案件：${outline.core_mystery}
角色：${characters.map(c => c.name).join(', ')}

要求：
1. 生成15-20个线索
2. 线索之间要有逻辑关联
3. 形成3-4条证据链
4. 包含红鲱鱼（误导线索）
5. 标注每个线索的重要性和发现难度

返回JSON格式，包含：
- clues数组
- evidence_chains对象
- clue_relationships（线索之间的关系图）
`;

        const clueNetwork = await this.ai.generate(prompt);
        const parsed = JSON.parse(clueNetwork);
        
        // 保存线索
        for (const clue of parsed.clues) {
            await this.saveClueToDb(caseId, clue);
        }
        
        return parsed;
    }

    // 步骤4：智能生成对话触发器
    async generateSmartTriggers(caseId, characters, clues, acts) {
        const triggers = [];
        
        // 为每个线索生成多种触发方式
        for (const clue of clues) {
            const prompt = `
为线索"${clue.clue_name}"设计3-5种对话触发方式。

线索描述：${clue.description}
相关角色：${clue.related_characters.join(', ')}
重要性：${clue.importance_level}

要求：
1. 设计自然的关键词组合
2. 考虑玩家可能的提问方式
3. 设置合理的前置条件
4. 为不同角色设计不同的回应
5. 有些触发需要多次对话才能解锁

返回JSON数组：
[
    {
        "character_name": "角色名",
        "act_number": 1,
        "trigger_keywords": ["关键词1", "关键词2"],
        "trigger_conditions": {},
        "response_template": "回应内容",
        "priority": 10
    }
]
`;
            
            const clueTriggers = await this.ai.generate(prompt);
            triggers.push(...JSON.parse(clueTriggers));
        }
        
        // 批量保存
        for (const trigger of triggers) {
            await this.saveDialogueTriggerToDb(caseId, trigger, characters);
        }
        
        return triggers;
    }

    // 步骤5：生成动态对话系统
    async generateDynamicDialogue(caseId, character, context) {
        const { playerMessage, currentAct, discoveredClues, dialogueHistory } = context;
        
        const prompt = `
你正在扮演角色：${character.name}

角色信息：
- 性格：${character.personality}
- 秘密：${JSON.stringify(character.background.secrets)}
- 当前幕：第${currentAct}幕
- 说话风格：${character.dialogue_style.tone}

玩家说：${playerMessage}

对话历史：${JSON.stringify(dialogueHistory.slice(-3))}
玩家已发现的线索：${discoveredClues.join(', ')}

要求：
1. 根据角色性格回应
2. 如果玩家提到敏感话题，要有所保留或撒谎
3. 如果玩家已经掌握证据，可以适当透露更多
4. 回应要自然，不要生硬
5. 可以反问玩家或引导话题

返回JSON：
{
    "response": "回应内容",
    "emotion": "当前情绪",
    "hints": ["可能的提示"],
    "should_trigger_clue": "如果应该触发线索，返回线索ID，否则null"
}
`;

        const response = await this.ai.generate(prompt);
        return JSON.parse(response);
    }

    // ============================================
    // 智能幕转换系统
    // ============================================

    async analyzeActProgress(caseId, playerId) {
        const progress = await this.getPlayerProgress(playerId, caseId);
        const currentAct = await this.getCurrentAct(caseId, progress.current_act_number);
        
        // 分析玩家进度
        const analysis = {
            cluesFound: progress.clues_discovered.length,
            cluesNeeded: currentAct.available_clues.length,
            charactersInteracted: progress.characters_met.length,
            objectivesCompleted: await this.checkObjectivesCompleted(progress, currentAct),
            readyForNextAct: false
        };
        
        // 使用AI判断是否应该推进
        const prompt = `
分析玩家是否准备好进入下一幕：

当前幕目标：${currentAct.objectives.join(', ')}
玩家已发现线索：${analysis.cluesFound}/${analysis.cluesNeeded}
已对话角色数：${analysis.charactersInteracted}
完成的目标：${analysis.objectivesCompleted.join(', ')}

判断：
1. 玩家是否收集到足够信息？
2. 是否理解了当前幕的核心谜团？
3. 是否应该推进到下一幕？

返回JSON：
{
    "ready": true/false,
    "reason": "原因说明",
    "suggestions": ["给玩家的提示"]
}
`;

        const aiAnalysis = await this.ai.generate(prompt);
        return { ...analysis, ...JSON.parse(aiAnalysis) };
    }

    // ============================================
    // 自适应难度系统
    // ============================================

    async adjustDifficulty(playerId, caseId) {
        const progress = await this.getPlayerProgress(playerId, caseId);
        const dialogueCount = await this.getDialogueCount(playerId, caseId);
        const timeSpent = Date.now() - new Date(progress.started_at).getTime();
        
        // 分析玩家表现
        const performance = {
            cluesPerMinute: progress.clues_discovered.length / (timeSpent / 60000),
            dialogueEfficiency: progress.clues_discovered.length / dialogueCount,
            timeInCurrentAct: timeSpent
        };
        
        // 如果玩家卡住了，提供帮助
        if (performance.timeInCurrentAct > 30 * 60 * 1000 && progress.clues_discovered.length < 3) {
            return {
                shouldHelp: true,
                helpType: 'hint',
                hint: await this.generateHint(caseId, progress)
            };
        }
        
        // 如果玩家进展太快，增加难度
        if (performance.cluesPerMinute > 2) {
            return {
                shouldHelp: false,
                adjustment: 'increase_difficulty',
                action: 'hide_more_clues'
            };
        }
        
        return { shouldHelp: false };
    }

    async generateHint(caseId, progress) {
        const currentAct = await this.getCurrentAct(caseId, progress.current_act_number);
        const undiscoveredClues = currentAct.available_clues.filter(
            clueId => !progress.clues_discovered.includes(clueId)
        );
        
        const prompt = `
玩家似乎卡住了。生成一个微妙的提示，不要直接告诉答案。

当前幕：${currentAct.act_name}
目标：${currentAct.objectives.join(', ')}
已发现线索：${progress.clues_discovered.join(', ')}
未发现的重要线索：${undiscoveredClues.slice(0, 3).join(', ')}

生成一个引导性的提示，让玩家知道应该：
1. 和谁对话
2. 问什么问题
3. 去哪里调查

提示要自然，像是侦探的直觉。
`;

        return await this.ai.generate(prompt);
    }

    // ============================================
    // 质量检查系统
    // ============================================

    async validateStoryLogic(caseId) {
        const caseData = await this.getCaseData(caseId);
        const characters = await this.getCharacters(caseId);
        const clues = await this.getClues(caseId);
        const triggers = await this.getDialogueTriggers(caseId);
        
        const prompt = `
检查以下案件的逻辑一致性：

案件：${JSON.stringify(caseData)}
角色：${JSON.stringify(characters)}
线索：${JSON.stringify(clues)}

检查项：
1. 时间线是否合理？
2. 角色动机是否充分？
3. 证据链是否完整？
4. 是否有逻辑漏洞？
5. 所有线索是否都能被触发？
6. 对话触发器是否覆盖了所有关键线索？

返回JSON：
{
    "valid": true/false,
    "issues": ["问题1", "问题2"],
    "suggestions": ["改进建议1", "建议2"],
    "score": 1-10
}
`;

        const validation = await this.ai.generate(prompt);
        const result = JSON.parse(validation);
        
        // 保存质量评估
        await this.saveQualityAssessment(caseId, result);
        
        return result;
    }

    // ============================================
    // 辅助方法
    // ============================================

    async saveCharacterToDb(caseId, character) {
        const result = await this.db.query(`
            INSERT INTO characters (
                case_id, name, age, gender, occupation, relationship_to_victim,
                social_status, appearance, personality, background, case_info,
                dialogue_style, knowledge_graph
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)
            RETURNING id
        `, [
            caseId, character.name, character.age, character.gender,
            character.occupation, character.relationship_to_victim,
            character.social_status, character.appearance, character.personality,
            JSON.stringify(character.background), JSON.stringify(character.case_info),
            JSON.stringify(character.dialogue_style), JSON.stringify(character.knowledge_graph)
        ]);
        
        return result.rows[0].id;
    }

    async saveClueToDb(caseId, clue) {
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
            clue.related_evidence_chains || [], clue.contradictions || [],
            clue.is_hidden || false, clue.unlock_conditions
        ]);
    }

    async saveDialogueTriggerToDb(caseId, trigger, characters) {
        // 查找角色ID
        let characterId = null;
        if (trigger.character_name) {
            const char = characters.find(c => c.name === trigger.character_name);
            characterId = char ? char.id : null;
        }
        
        await this.db.query(`
            INSERT INTO dialogue_triggers (
                case_id, character_id, act_number, trigger_keywords,
                trigger_conditions, unlocked_clue_id, response_template,
                trigger_once, priority
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
        `, [
            caseId, characterId, trigger.act_number,
            trigger.trigger_keywords, JSON.stringify(trigger.trigger_conditions || {}),
            trigger.unlocked_clue_id, trigger.response_template,
            trigger.trigger_once !== false, trigger.priority || 5
        ]);
    }

    async getPlayerProgress(playerId, caseId) {
        const result = await this.db.query(`
            SELECT * FROM player_progress
            WHERE player_id = $1 AND case_id = $2
        `, [playerId, caseId]);
        
        return result.rows[0];
    }

    async getCurrentAct(caseId, actNumber) {
        const result = await this.db.query(`
            SELECT * FROM acts
            WHERE case_id = $1 AND act_number = $2
        `, [caseId, actNumber]);
        
        return result.rows[0];
    }

    async getDialogueCount(playerId, caseId) {
        const result = await this.db.query(`
            SELECT COUNT(*) FROM dialogue_logs
            WHERE player_id = $1 AND case_id = $2
        `, [playerId, caseId]);
        
        return parseInt(result.rows[0].count);
    }

    async checkObjectivesCompleted(progress, act) {
        // 简化版：检查目标完成情况
        const completed = [];
        
        // 这里可以根据实际目标类型进行更复杂的检查
        if (progress.clues_discovered.length >= 3) {
            completed.push('收集基础线索');
        }
        
        if (progress.characters_met.length >= 2) {
            completed.push('访谈关键角色');
        }
        
        return completed;
    }

    async saveQualityAssessment(caseId, validation) {
        await this.db.query(`
            INSERT INTO quality_assessments (
                content_type, content_id, logic_consistency_score,
                narrative_quality_score, playability_score, issues_found,
                improvements_suggested, overall_rating
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
        `, [
            'case', caseId, validation.score, validation.score,
            validation.score, validation.issues, validation.suggestions,
            validation.score >= 8 ? '优秀' : validation.score >= 6 ? '良好' : '需要改进'
        ]);
    }

    async getCaseData(caseId) {
        const result = await this.db.query('SELECT * FROM cases WHERE id = $1', [caseId]);
        return result.rows[0];
    }

    async getCharacters(caseId) {
        const result = await this.db.query('SELECT * FROM characters WHERE case_id = $1', [caseId]);
        return result.rows;
    }

    async getClues(caseId) {
        const result = await this.db.query('SELECT * FROM clues WHERE case_id = $1', [caseId]);
        return result.rows;
    }

    async getDialogueTriggers(caseId) {
        const result = await this.db.query('SELECT * FROM dialogue_triggers WHERE case_id = $1', [caseId]);
        return result.rows;
    }
}

module.exports = AdvancedStoryGenerator;
