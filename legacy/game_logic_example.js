// 多幕剧情系统 - 游戏逻辑示例

class ActSystem {
    constructor(db, playerId, caseId) {
        this.db = db;
        this.playerId = playerId;
        this.caseId = caseId;
    }

    // 初始化玩家进度
    async initializePlayer() {
        const progress = await this.db.query(`
            INSERT INTO player_progress (player_id, case_id, current_act_number)
            VALUES ($1, $2, 1)
            ON CONFLICT (player_id, case_id) DO NOTHING
            RETURNING *
        `, [this.playerId, this.caseId]);
        
        return progress.rows[0];
    }

    // 获取当前幕的信息
    async getCurrentAct() {
        const progress = await this.getPlayerProgress();
        const act = await this.db.query(`
            SELECT * FROM acts 
            WHERE case_id = $1 AND act_number = $2
        `, [this.caseId, progress.current_act_number]);
        
        return act.rows[0];
    }

    // 处理玩家对话
    async handleDialogue(characterId, playerMessage) {
        const progress = await this.getPlayerProgress();
        const currentAct = await this.getCurrentAct();
        
        // 1. 检查是否触发线索
        const triggeredClues = await this.checkDialogueTriggers(
            characterId, 
            playerMessage, 
            currentAct.act_number,
            progress
        );
        
        // 2. 生成NPC回应（这里可以调用AI）
        const npcResponse = await this.generateNPCResponse(
            characterId, 
            playerMessage, 
            triggeredClues
        );
        
        // 3. 记录对话
        await this.db.query(`
            INSERT INTO dialogue_logs 
            (player_id, case_id, character_id, act_number, player_message, npc_response, clues_triggered)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
        `, [
            this.playerId, 
            this.caseId, 
            characterId, 
            currentAct.act_number, 
            playerMessage, 
            npcResponse,
            triggeredClues.map(c => c.clue_id)
        ]);
        
        // 4. 更新玩家进度
        if (triggeredClues.length > 0) {
            await this.addDiscoveredClues(triggeredClues.map(c => c.clue_id));
        }
        
        // 5. 检查是否需要转换幕
        const shouldTransition = await this.checkActTransition();
        
        return {
            npcResponse,
            triggeredClues,
            actTransition: shouldTransition
        };
    }

    // 检查对话触发器
    async checkDialogueTriggers(characterId, message, actNumber, progress) {
        // 获取所有可能的触发器
        const triggers = await this.db.query(`
            SELECT dt.*, c.clue_name, c.description
            FROM dialogue_triggers dt
            LEFT JOIN clues c ON dt.unlocked_clue_id = c.clue_id
            WHERE dt.case_id = $1 
            AND (dt.character_id = $2 OR dt.character_id IS NULL)
            AND (dt.act_number = $3 OR dt.act_number IS NULL)
            ORDER BY dt.priority DESC
        `, [this.caseId, characterId, actNumber]);
        
        const triggeredClues = [];
        
        for (const trigger of triggers.rows) {
            // 检查是否已触发过
            if (trigger.trigger_once && progress.triggered_events.includes(`trigger_${trigger.id}`)) {
                continue;
            }
            
            // 检查关键词匹配
            const hasKeyword = trigger.trigger_keywords.some(keyword => 
                message.toLowerCase().includes(keyword.toLowerCase())
            );
            
            if (!hasKeyword) continue;
            
            // 检查额外条件
            const conditionsMet = await this.checkTriggerConditions(
                trigger.trigger_conditions, 
                progress, 
                characterId
            );
            
            if (conditionsMet) {
                triggeredClues.push({
                    clue_id: trigger.unlocked_clue_id,
                    clue_name: trigger.clue_name,
                    description: trigger.description,
                    response_template: trigger.response_template
                });
                
                // 标记为已触发
                await this.markEventTriggered(`trigger_${trigger.id}`);
            }
        }
        
        return triggeredClues;
    }

    // 检查触发条件
    async checkTriggerConditions(conditions, progress, characterId) {
        if (!conditions) return true;
        
        // 检查是否拥有特定线索
        if (conditions.clues_owned) {
            const hasAllClues = conditions.clues_owned.every(clueId => 
                progress.clues_discovered.includes(clueId)
            );
            if (!hasAllClues) return false;
        }
        
        // 检查最小对话次数
        if (conditions.min_dialogue_count) {
            const dialogueCount = await this.db.query(`
                SELECT COUNT(*) FROM dialogue_logs
                WHERE player_id = $1 AND case_id = $2
            `, [this.playerId, this.caseId]);
            
            if (parseInt(dialogueCount.rows[0].count) < conditions.min_dialogue_count) {
                return false;
            }
        }
        
        // 检查与特定角色的对话次数
        if (conditions.dialogue_count_with_character) {
            const charDialogueCount = await this.db.query(`
                SELECT COUNT(*) FROM dialogue_logs
                WHERE player_id = $1 AND case_id = $2 AND character_id = $3
            `, [this.playerId, this.caseId, characterId]);
            
            if (parseInt(charDialogueCount.rows[0].count) < conditions.dialogue_count_with_character) {
                return false;
            }
        }
        
        return true;
    }

    // 检查幕转换
    async checkActTransition() {
        const progress = await this.getPlayerProgress();
        
        const transitions = await this.db.query(`
            SELECT * FROM act_transitions
            WHERE case_id = $1 AND from_act_number = $2
        `, [this.caseId, progress.current_act_number]);
        
        for (const transition of transitions.rows) {
            const conditions = transition.conditions;
            
            // 检查线索条件
            if (conditions.clues_found) {
                const hasAllClues = conditions.clues_found.every(clueId => 
                    progress.clues_discovered.includes(clueId)
                );
                if (!hasAllClues) continue;
            }
            
            // 检查对话角色数量
            if (conditions.min_characters_talked) {
                const talkedCount = await this.db.query(`
                    SELECT COUNT(DISTINCT character_id) FROM dialogue_logs
                    WHERE player_id = $1 AND case_id = $2
                `, [this.playerId, this.caseId]);
                
                if (parseInt(talkedCount.rows[0].count) < conditions.min_characters_talked) {
                    continue;
                }
            }
            
            // 检查是否与所有角色对话
            if (conditions.all_characters_talked) {
                const currentAct = await this.getCurrentAct();
                const talkedChars = await this.db.query(`
                    SELECT DISTINCT character_id FROM dialogue_logs
                    WHERE player_id = $1 AND case_id = $2
                `, [this.playerId, this.caseId]);
                
                const talkedIds = talkedChars.rows.map(r => r.character_id);
                const allTalked = currentAct.available_characters.every(id => 
                    talkedIds.includes(id)
                );
                
                if (!allTalked) continue;
            }
            
            // 满足条件，执行转换
            await this.transitionToAct(transition.to_act_number);
            
            return {
                transitioned: true,
                newActNumber: transition.to_act_number,
                dialogue: transition.trigger_dialogue
            };
        }
        
        return { transitioned: false };
    }

    // 转换到新的幕
    async transitionToAct(newActNumber) {
        await this.db.query(`
            UPDATE player_progress
            SET current_act_number = $1, last_played_at = CURRENT_TIMESTAMP
            WHERE player_id = $2 AND case_id = $3
        `, [newActNumber, this.playerId, this.caseId]);
        
        console.log(`玩家 ${this.playerId} 进入第 ${newActNumber} 幕`);
    }

    // 添加发现的线索
    async addDiscoveredClues(clueIds) {
        await this.db.query(`
            UPDATE player_progress
            SET clues_discovered = array_cat(clues_discovered, $1::varchar[])
            WHERE player_id = $2 AND case_id = $3
        `, [clueIds, this.playerId, this.caseId]);
    }

    // 标记事件已触发
    async markEventTriggered(eventId) {
        await this.db.query(`
            UPDATE player_progress
            SET triggered_events = array_append(triggered_events, $1)
            WHERE player_id = $2 AND case_id = $3
        `, [eventId, this.playerId, this.caseId]);
    }

    // 获取玩家进度
    async getPlayerProgress() {
        const result = await this.db.query(`
            SELECT * FROM player_progress
            WHERE player_id = $1 AND case_id = $2
        `, [this.playerId, this.caseId]);
        
        return result.rows[0];
    }

    // 生成NPC回应（可以集成AI）
    async generateNPCResponse(characterId, playerMessage, triggeredClues) {
        // 如果触发了线索，使用触发器的回应模板
        if (triggeredClues.length > 0) {
            return triggeredClues[0].response_template;
        }
        
        // 否则调用AI生成回应
        const character = await this.db.query(`
            SELECT * FROM characters WHERE id = $1
        `, [characterId]);
        
        // 这里可以调用你的AI服务
        // const aiResponse = await callAI(character, playerMessage);
        
        return "这是一个普通的回应..."; // 占位符
    }
}

// ============================================
// 使用示例
// ============================================

async function gameExample() {
    const actSystem = new ActSystem(db, 'player_123', 1);
    
    // 初始化玩家
    await actSystem.initializePlayer();
    
    // 玩家与管家对话
    const result = await actSystem.handleDialogue(
        1, // 管家的ID
        "请问您知道钥匙在哪里吗？" // 包含关键词"钥匙"
    );
    
    console.log('NPC回应:', result.npcResponse);
    console.log('触发的线索:', result.triggeredClues);
    
    if (result.actTransition.transitioned) {
        console.log('剧情推进:', result.actTransition.dialogue);
    }
}

module.exports = ActSystem;
