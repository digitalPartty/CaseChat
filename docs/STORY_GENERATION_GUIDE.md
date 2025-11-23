# AI侦探游戏 - 故事生成系统完整指南

## 系统架构

```
玩家开始游戏
    ↓
[故事生成器] → 生成案件、角色、线索、幕结构
    ↓
[游戏引擎] → 玩家与NPC对话
    ↓
[对话触发系统] → 检测关键词 → 解锁线索
    ↓
[幕转换系统] → 检查条件 → 推进剧情
    ↓
玩家揭露真相
```

## 核心功能

### 1. 多幕剧情系统

每个案件分为3幕：
- **第一幕**：案发现场，初步调查
- **第二幕**：深入访谈，发现矛盾
- **第三幕**：证据对质，揭露真相

### 2. 对话触发线索

玩家在对话中提到关键词时，自动触发新线索：

```javascript
// 示例：玩家说"钥匙在哪里？"
触发器检测到关键词 "钥匙"
→ 检查前置条件（是否已对话2次）
→ 解锁线索 "clue_002: 失踪的书房钥匙"
→ NPC回应："其实...那天晚上我发现书房的钥匙不见了"
```

### 3. 智能幕转换

当玩家满足条件时，自动推进到下一幕：

```javascript
条件：
- 发现3个关键线索 ✓
- 与2个角色对话 ✓
- 发现1个矛盾点 ✓

→ 触发转换
→ 显示过场对话
→ 进入第二幕
→ 解锁新场景和角色
```

## 使用流程

### 方式一：一键生成完整案件

```javascript
const StoryGenerator = require('./story_generator');
const generator = new StoryGenerator(db, aiClient);

// 生成完整案件
const result = await generator.generateCompleteCase({
    worldbookId: 1,
    theme: '豪宅谋杀',
    difficulty: '中等',
    actCount: 3
});

console.log('案件ID:', result.caseId);
console.log('生成了', result.characters.length, '个角色');
console.log('生成了', result.clues.length, '个线索');
console.log('生成了', result.triggers.length, '个对话触发器');
```

### 方式二：分步生成（推荐）

```javascript
const AdvancedStoryGenerator = require('./story_generator_advanced');
const generator = new AdvancedStoryGenerator(db, aiClient);

// 步骤1：生成大纲
const outline = await generator.generateOutline({
    theme: '豪宅谋杀',
    difficulty: '中等',
    playerPreferences: { likes: ['推理', '心理'], dislikes: ['血腥'] }
});

// 步骤2：扩展角色（可以人工审核和修改）
const characters = await generator.expandCharacters(outline, caseId);

// 步骤3：生成线索网络
const clueNetwork = await generator.generateClueNetwork(caseId, outline, characters);

// 步骤4：生成对话触发器
const triggers = await generator.generateSmartTriggers(caseId, characters, clueNetwork.clues, acts);

// 步骤5：质量检查
const validation = await generator.validateStoryLogic(caseId);
if (!validation.valid) {
    console.log('发现问题:', validation.issues);
    console.log('改进建议:', validation.suggestions);
}
```

## 游戏运行时

### 处理玩家对话

```javascript
const ActSystem = require('./game_logic_example');
const actSystem = new ActSystem(db, playerId, caseId);

// 玩家与管家对话
const result = await actSystem.handleDialogue(
    1, // 管家ID
    "请问您知道钥匙在哪里吗？"
);

// 返回结果
{
    npcResponse: "管家犹豫了一下：其实...那天晚上我发现书房的钥匙不见了",
    triggeredClues: [
        {
            clue_id: "clue_002",
            clue_name: "失踪的书房钥匙",
            description: "管家发现书房钥匙在案发当晚失踪"
        }
    ],
    actTransition: {
        transitioned: false
    }
}
```

### 动态生成对话

```javascript
const generator = new AdvancedStoryGenerator(db, aiClient);

// 根据上下文动态生成NPC回应
const response = await generator.generateDynamicDialogue(caseId, character, {
    playerMessage: "你当时在哪里？",
    currentAct: 2,
    discoveredClues: ["clue_001", "clue_002"],
    dialogueHistory: [...]
});

// AI会根据角色性格、已发现线索、对话历史生成自然的回应
```

### 自适应难度

```javascript
// 系统自动检测玩家是否卡住
const adjustment = await generator.adjustDifficulty(playerId, caseId);

if (adjustment.shouldHelp) {
    // 显示提示
    console.log('提示:', adjustment.hint);
    // 例如："也许你应该再问问管家关于那天晚上的事情"
}
```

## 数据库结构说明

### 核心表

1. **acts** - 幕信息
   - 定义每一幕的场景、角色、线索
   - 设置目标和剧情背景

2. **act_transitions** - 幕转换条件
   - 定义从一幕到另一幕的触发条件
   - 设置过场对话

3. **dialogue_triggers** - 对话触发器
   - 关键词匹配
   - 前置条件检查
   - 解锁的线索ID
   - NPC回应模板

4. **player_progress** - 玩家进度
   - 当前幕
   - 已发现线索
   - 对话历史
   - 已触发事件

5. **dialogue_logs** - 对话记录
   - 完整对话历史
   - 触发的线索记录

## 高级功能

### 1. 多路径剧情

```javascript
// 根据玩家选择，生成不同的剧情分支
const branch = await generator.generateBranch({
    currentAct: 2,
    playerChoices: ['怀疑管家', '相信管家的证词'],
    discoveredClues: [...]
});
```

### 2. 动态难度调整

```javascript
// 系统监控玩家表现
- 如果玩家30分钟没有进展 → 提供提示
- 如果玩家进展太快 → 隐藏更多线索
- 如果玩家多次失败 → 降低触发条件
```

### 3. 质量保证

```javascript
// 自动检查故事逻辑
const validation = await generator.validateStoryLogic(caseId);

检查项：
✓ 时间线是否合理
✓ 角色动机是否充分
✓ 证据链是否完整
✓ 所有线索是否可触发
✓ 对话触发器覆盖率
```

## 最佳实践

### 1. 对话触发器设计

```javascript
// ✓ 好的设计
{
    trigger_keywords: ["钥匙", "门锁", "进入"],
    trigger_conditions: { min_dialogue_count: 2 },
    priority: 10
}

// ✗ 不好的设计
{
    trigger_keywords: ["钥匙"],  // 太单一
    trigger_conditions: {},      // 没有条件，太容易触发
    priority: 0
}
```

### 2. 幕转换条件

```javascript
// ✓ 好的设计 - 多维度条件
{
    conditions: {
        clues_found: ["clue_001", "clue_002", "clue_003"],
        min_characters_talked: 2,
        contradictions_found: 1
    }
}

// ✗ 不好的设计 - 单一条件
{
    conditions: {
        clues_found: ["clue_001"]  // 太简单
    }
}
```

### 3. 线索设计

```javascript
// 关键线索应该有多种触发方式
线索："失踪的钥匙"

触发方式1：与管家对话，提到"钥匙"
触发方式2：调查书房，检查抽屉
触发方式3：与其他角色对话，提到"书房"
触发方式4：在第二幕自动解锁（如果玩家卡住）
```

## 性能优化

### 1. 批量生成

```javascript
// 使用Promise.all并行生成
const [characters, scenes, clues] = await Promise.all([
    generator.generateCharacters(caseId, outline),
    generator.generateScenes(caseId, outline),
    generator.generateClues(caseId, outline)
]);
```

### 2. 缓存策略

```javascript
// 缓存常用数据
const cache = {
    currentAct: null,
    characters: null,
    triggers: null
};

// 只在幕转换时刷新缓存
```

### 3. 增量生成

```javascript
// 不要一次生成所有内容
// 第一幕开始时，只生成第一幕的内容
// 玩家接近第二幕时，后台生成第二幕内容
```

## 调试技巧

### 1. 查看玩家进度

```sql
SELECT 
    pp.*,
    a.act_name,
    array_length(pp.clues_discovered, 1) as clue_count
FROM player_progress pp
JOIN acts a ON a.case_id = pp.case_id AND a.act_number = pp.current_act_number
WHERE pp.player_id = 'player_123';
```

### 2. 查看触发器覆盖率

```sql
SELECT 
    c.clue_name,
    COUNT(dt.id) as trigger_count
FROM clues c
LEFT JOIN dialogue_triggers dt ON dt.unlocked_clue_id = c.clue_id
WHERE c.case_id = 1
GROUP BY c.clue_id, c.clue_name
HAVING COUNT(dt.id) = 0;  -- 找出没有触发器的线索
```

### 3. 测试对话触发

```javascript
// 测试特定关键词是否能触发线索
const testKeyword = async (keyword) => {
    const result = await actSystem.handleDialogue(1, keyword);
    console.log('触发的线索:', result.triggeredClues);
};

await testKeyword("钥匙");
await testKeyword("遗嘱");
await testKeyword("不在场证明");
```

## 常见问题

### Q: 玩家一直卡在某一幕怎么办？

A: 使用自适应难度系统：
```javascript
const adjustment = await generator.adjustDifficulty(playerId, caseId);
if (adjustment.shouldHelp) {
    // 显示提示或降低触发条件
}
```

### Q: 如何确保所有线索都能被发现？

A: 为每个关键线索设计多种触发方式，并在质量检查时验证：
```javascript
const validation = await generator.validateStoryLogic(caseId);
// 检查是否所有线索都有触发器
```

### Q: 如何处理玩家的意外提问？

A: 使用动态对话生成：
```javascript
const response = await generator.generateDynamicDialogue(caseId, character, context);
// AI会根据上下文生成合理的回应
```

## 总结

这个系统的核心优势：

1. **自然的线索触发** - 通过对话关键词，而不是点击按钮
2. **智能剧情推进** - 根据玩家进度自动转换幕
3. **AI驱动生成** - 自动生成完整的案件和对话
4. **自适应难度** - 根据玩家表现调整难度
5. **质量保证** - 自动检查逻辑一致性

开始使用：
1. 运行数据库迁移：`psql -f database/schema.sql`
2. 生成第一个案件：`node story_generator.js`
3. 启动游戏引擎：`node game_logic_example.js`
