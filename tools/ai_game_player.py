#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI对话游戏 - 使用JSON数据和AI对话玩侦探游戏
"""

import json
import os
from pathlib import Path


class AIGamePlayer:
    """AI对话游戏玩家"""
    
    def __init__(self, case_file="complete_case.json"):
        # 加载案件数据
        with open(case_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        
        # 游戏状态
        self.current_act = 1
        self.discovered_clues = []
        self.talked_characters = []
        self.current_scene = "scene_chapel"
        self.dialogue_count = 0
        
        print("="*60)
        print(f"🎮 {self.data['case']['title']}")
        print("="*60)
        print(f"\n{self.data['case']['description']}")
        print(f"\n{self.data['case']['background']}\n")
    
    def generate_game_prompt(self):
        """生成游戏提示词"""
        
        # 获取当前幕信息
        current_act_data = [act for act in self.data['acts'] if act['act_number'] == self.current_act][0]
        
        # 获取当前场景信息
        current_scene_data = [s for s in self.data['scenes'] if s['scene_id'] == self.current_scene][0]
        
        # 获取可用角色
        available_chars = [c for c in self.data['characters'] if c['name'] in current_act_data['available_characters']]
        
        prompt = f"""# 侦探游戏 - {self.data['case']['title']}

## 你的角色
你是一名侦探，正在调查一起谋杀案。你需要通过对话、调查场景、收集线索来找出真相。

## 当前状态

### 第{self.current_act}幕：{current_act_data['act_name']}
{current_act_data['narrative_context']}

**目标：**
{chr(10).join(f"- {obj}" for obj in current_act_data['objectives'])}

### 当前场景：{current_scene_data['scene_name']}
{current_scene_data['description']}
氛围：{current_scene_data['atmosphere']}

**可调查物品：**
{chr(10).join(f"- {obj['name']}: {obj['description']}" for obj in current_scene_data['investigatable_objects'])}

**在场人物：**
{chr(10).join(f"- {npc}" for npc in current_scene_data['npcs_present'])}

### 可对话角色
"""
        
        for char in available_chars:
            prompt += f"\n**{char['name']}**（{char['age']}岁，{char['occupation']}）\n"
            prompt += f"- 外貌：{char['appearance']}\n"
            prompt += f"- 性格：{char['personality']}\n"
            if char['name'] in self.talked_characters:
                prompt += f"- 证词：{char['case_info']['testimony']}\n"
        
        prompt += f"""

### 已发现的线索（{len(self.discovered_clues)}个）
"""
        
        if self.discovered_clues:
            for clue_id in self.discovered_clues:
                clue = [c for c in self.data['clues'] if c['clue_id'] == clue_id][0]
                prompt += f"\n**{clue['clue_name']}** ({clue['importance_level']})\n"
                prompt += f"{clue['description']}\n"
        else:
            prompt += "暂无\n"
        
        prompt += f"""

## 游戏规则

### 你可以做什么
1. **对话** - 与在场角色对话，询问问题
   - 例如："我想问管家关于钥匙的事"
   - 例如："爱德华，你当晚在哪里？"

2. **调查** - 检查场景中的物品
   - 例如："我要检查祈祷台"
   - 例如："调查墙上的烛台"

3. **移动** - 前往其他场景
   - 可前往：{', '.join(current_scene_data['connected_scenes'])}

4. **推理** - 整理线索，提出推理
   - 例如："我认为凶手是..."

### 对话触发线索
当你询问特定话题时，可能会触发新线索：
"""
        
        # 显示当前幕可用的触发器提示
        current_triggers = [t for t in self.data['dialogue_triggers'] if t['act_number'] == self.current_act]
        
        for trigger in current_triggers[:3]:  # 只显示前3个作为提示
            char_name = trigger['character_name'] or "任何角色"
            keywords = ', '.join(trigger['trigger_keywords'][:2])
            prompt += f"- 向{char_name}询问关于：{keywords}\n"
        
        prompt += f"""

## AI扮演规则

你需要扮演游戏中的所有NPC角色，根据他们的性格和知识回应玩家。

### 角色信息
"""
        
        for char in available_chars:
            prompt += f"\n**{char['name']}**\n"
            prompt += f"- 说话风格：{char['dialogue_style']['tone']}\n"
            prompt += f"- 常用语：{', '.join(char['dialogue_style']['example_phrases'])}\n"
            prompt += f"- 知道的信息：{', '.join(char['knowledge_graph']['knows_about'][:3])}\n"
            prompt += f"- 透露条件：{', '.join(char['knowledge_graph']['will_reveal_when'][:2])}\n"
            
            # 如果是凶手，特别标注
            if char['case_info']['is_killer']:
                prompt += f"- ⚠️ 此人是凶手，回答时要隐瞒真相，但可以留下破绽\n"
        
        prompt += f"""

### 线索触发机制
当玩家询问以下关键词时，触发对应线索：
"""
        
        for trigger in current_triggers:
            clue = [c for c in self.data['clues'] if c['clue_id'] == trigger['unlocked_clue_id']][0]
            if clue['clue_id'] not in self.discovered_clues:
                keywords = ', '.join(trigger['trigger_keywords'])
                prompt += f"\n- 关键词：[{keywords}] → 解锁线索：{clue['clue_name']}\n"
        
        prompt += f"""

### 回应格式
当玩家行动时，你需要：

1. **对话回应**
   - 以角色身份回应
   - 符合角色性格
   - 如果触发线索，在回应中自然地透露信息
   - 格式：[角色名]："对话内容"

2. **线索提示**
   - 如果触发了新线索，明确说明
   - 格式：💡 **发现新线索：线索名称**

3. **场景描述**
   - 描述调查结果
   - 提供氛围感

4. **幕转换**
   - 当玩家收集到足够线索时，提示可以进入下一幕
   - 格式：✨ **可以进入第X幕了！**

## 当前游戏状态总结
- 第{self.current_act}幕：{current_act_data['act_name']}
- 当前场景：{current_scene_data['scene_name']}
- 已发现线索：{len(self.discovered_clues)}个
- 已对话角色：{len(self.talked_characters)}人

## 开始游戏
玩家现在可以开始行动了。请等待玩家的指令，然后根据上述规则回应。
"""
        
        return prompt
    
    def save_prompt_to_file(self, filename="game_prompt.md"):
        """保存提示词到文件"""
        prompt = self.generate_game_prompt()
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        print(f"✓ 游戏提示词已保存到: {filename}")
        print(f"\n📋 使用方法：")
        print(f"1. 复制 {filename} 的内容")
        print(f"2. 粘贴到AI对话（Claude、ChatGPT等）")
        print(f"3. 开始游戏！")
        
        return prompt
    
    def generate_quick_start_guide(self):
        """生成快速开始指南"""
        guide = f"""# 快速开始游戏

## 第一步：复制提示词
打开 `game_prompt.md`，复制全部内容

## 第二步：粘贴到AI
将内容粘贴到你喜欢的AI对话工具：
- Claude
- ChatGPT
- Gemini
- 或其他AI

## 第三步：开始游戏
发送你的第一个行动，例如：

**对话示例：**
- "我想问管家肯特关于案发当晚的情况"
- "爱德华，你当时在哪里？"
- "神父，你知道什么秘密吗？"

**调查示例：**
- "我要仔细检查灵堂的现场"
- "调查墙上的烛台"
- "搜查图书室"

**移动示例：**
- "我要去花园看看"
- "前往图书室"

## 游戏目标
- 收集所有线索
- 发现角色的秘密
- 找出凶手
- 还原案件真相

## 提示
- 多问开放性问题
- 注意角色的反应和破绽
- 收集到关键线索后会自动进入下一幕
- 凶手是：{self.data['case']['truth']['killer']}（别偷看！）

祝你游戏愉快！🎮
"""
        
        with open("GAME_QUICK_START.md", 'w', encoding='utf-8') as f:
            f.write(guide)
        
        print(f"✓ 快速开始指南已保存到: GAME_QUICK_START.md")


def main():
    """主函数"""
    print("="*60)
    print("AI对话游戏生成器")
    print("="*60)
    print()
    
    # 创建游戏
    game = AIGamePlayer("complete_case.json")
    
    # 生成提示词
    game.save_prompt_to_file("game_prompt.md")
    
    # 生成快速开始指南
    game.generate_quick_start_guide()
    
    print("\n" + "="*60)
    print("准备完成！")
    print("="*60)
    print("\n现在你可以：")
    print("1. 打开 game_prompt.md")
    print("2. 复制内容到AI对话")
    print("3. 开始玩游戏！")
    print("\n或者查看 GAME_QUICK_START.md 了解详细玩法")


if __name__ == "__main__":
    main()
