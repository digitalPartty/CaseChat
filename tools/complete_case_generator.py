#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整案件生成器 - 基于模板生成完整的游戏数据
"""

import json
from pathlib import Path


def generate_complete_case(template_file="data/case_template.json", output_file="data/complete_case.json"):
    """生成完整案件"""
    
    print("="*60)
    print("完整案件生成器")
    print("="*60)
    
    # 读取模板
    template_path = Path(template_file)
    if not template_path.exists():
        # 尝试从项目根目录查找
        template_path = Path(__file__).parent.parent / template_file
    
    with open(template_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"\n✓ 读取模板: {template_file}")
    
    # 合并主角和NPC
    if 'characters_npc' in data:
        data['characters'].extend(data['characters_npc'])
        del data['characters_npc']
    
    print(f"✓ 角色数量: {len(data['characters'])}")
    print(f"✓ 线索数量: {len(data['clues'])}")
    
    # 生成场景
    data['scenes'] = generate_scenes(data)
    print(f"✓ 生成场景: {len(data['scenes'])}个")
    
    # 生成幕结构
    data['acts'] = generate_acts(data)
    print(f"✓ 生成幕结构: {len(data['acts'])}幕")
    
    # 生成对话触发器
    data['dialogue_triggers'] = generate_dialogue_triggers(data)
    print(f"✓ 生成对话触发器: {len(data['dialogue_triggers'])}个")
    
    # 保存
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✓ 保存完整案件到: {output_file}")
    print("\n" + "="*60)
    print("生成完成！")
    print("="*60)
    print(f"\n下一步：")
    print(f"  python import_to_database.py {output_file}")
    
    return data


def generate_scenes(data):
    """生成场景"""
    return [
        {
            "scene_id": "scene_chapel",
            "scene_name": "灵堂",
            "scene_type": "案发现场",
            "description": "庄园的灵堂，阴暗而庄严。墙上挂着家族画像，中央是祈祷台。",
            "connected_scenes": ["scene_entrance", "scene_garden"],
            "investigatable_objects": [
                {"name": "祈祷台", "description": "受害者倒在这里", "clue_id": "clue_001"},
                {"name": "墙上的烛台", "description": "位置似乎有些异常", "clue_id": ""}
            ],
            "npcs_present": ["管家肯特"],
            "special_events": [],
            "atmosphere": "阴森、压抑、神秘"
        },
        {
            "scene_id": "scene_entrance",
            "scene_name": "庄园大厅",
            "scene_type": "公共区域",
            "description": "宽敞的大厅，水晶吊灯，大理石地板。通往各个房间。",
            "connected_scenes": ["scene_chapel", "scene_library", "scene_garden"],
            "investigatable_objects": [],
            "npcs_present": [],
            "special_events": [],
            "atmosphere": "庄严、肃穆"
        },
        {
            "scene_id": "scene_library",
            "scene_name": "图书室",
            "scene_type": "室内区域",
            "description": "满墙的书架，皮质沙发，壁炉。爱德华常来的地方。",
            "connected_scenes": ["scene_entrance"],
            "investigatable_objects": [
                {"name": "书桌", "description": "有未收拾的书信", "clue_id": "clue_005"}
            ],
            "npcs_present": [],
            "special_events": [],
            "atmosphere": "安静、充满知识的气息"
        },
        {
            "scene_id": "scene_garden",
            "scene_name": "花园",
            "scene_type": "户外区域",
            "description": "精心修剪的花园，通往灵堂的小路。地上有新鲜的泥土痕迹。",
            "connected_scenes": ["scene_entrance", "scene_chapel"],
            "investigatable_objects": [
                {"name": "泥土痕迹", "description": "通向墙壁", "clue_id": "clue_002"}
            ],
            "npcs_present": ["傻子园丁"],
            "special_events": [],
            "atmosphere": "宁静、神秘"
        }
    ]


def generate_acts(data):
    """生成幕结构"""
    return [
        {
            "act_number": 1,
            "act_name": "案发现场",
            "description": "你刚刚抵达庄园，管家肯特神色慌张地迎接你。庄园主人被发现死在灵堂中。",
            "objectives": [
                "检查灵堂现场",
                "询问第一发现人管家",
                "收集初步证据"
            ],
            "available_scenes": ["scene_chapel", "scene_entrance", "scene_garden"],
            "available_characters": [char['name'] for char in data['characters'][:3]],
            "available_clues": ["clue_001", "clue_002"],
            "narrative_context": "凌晨1点，管家发现主人死在灵堂。门窗紧闭，像是密室。你需要找出真相。",
            "time_period": "案发当天凌晨"
        },
        {
            "act_number": 2,
            "act_name": "深入调查",
            "description": "初步证据显示这不是简单的密室。你需要深入调查所有相关人员。",
            "objectives": [
                "访谈所有相关人员",
                "寻找动机和秘密",
                "发现证词中的矛盾",
                "找到密室的真相"
            ],
            "available_scenes": ["scene_chapel", "scene_entrance", "scene_library", "scene_garden"],
            "available_characters": [char['name'] for char in data['characters']],
            "available_clues": ["clue_003", "clue_004", "clue_005", "clue_006"],
            "narrative_context": "随着调查深入，你发现每个人都有秘密。爱丽丝和爱德华的关系不寻常，神父似乎知道什么。",
            "time_period": "案发当天上午"
        },
        {
            "act_number": 3,
            "act_name": "真相大白",
            "description": "所有证据已收集完毕，是时候揭露真相了。",
            "objectives": [
                "整理证据链",
                "对质凶手",
                "还原案件真相"
            ],
            "available_scenes": ["scene_chapel"],
            "available_characters": [char['name'] for char in data['characters']],
            "available_clues": ["clue_007"],
            "narrative_context": "你召集所有人到灵堂，准备揭露这起谋杀案的真相。",
            "time_period": "案发当天下午"
        }
    ]


def generate_dialogue_triggers(data):
    """生成对话触发器"""
    triggers = []
    
    # 为每个线索生成触发器
    clue_keywords = {
        "clue_001": ["现场", "灵堂", "尸体", "密室"],
        "clue_002": ["痕迹", "泥土", "花园", "脚印"],
        "clue_003": ["书信", "信件", "爱丽丝", "情书"],
        "clue_004": ["争吵", "声音", "那晚", "听到"],
        "clue_005": ["爱德华", "信", "承诺", "解决"],
        "clue_006": ["身世", "洗礼", "秘密", "真相"],
        "clue_007": ["当晚", "去过", "在哪", "不在场"]
    }
    
    for clue in data['clues']:
        clue_id = clue['clue_id']
        
        # 确定在哪一幕可以获得
        act_number = 1 if clue_id in ['clue_001', 'clue_002'] else 2
        
        # 确定哪个角色会透露
        character_name = None
        for char in data['characters']:
            if char['name'] in clue.get('related_characters', []):
                character_name = char['name']
                break
        
        trigger = {
            "character_name": character_name,
            "act_number": act_number,
            "trigger_keywords": clue_keywords.get(clue_id, [clue['clue_name']]),
            "trigger_conditions": {
                "min_dialogue_count": 1 if act_number == 1 else 2
            },
            "unlocked_clue_id": clue_id,
            "response_template": f"关于{clue['clue_name']}...{clue['description'][:50]}",
            "trigger_once": True,
            "priority": 10 if clue['importance_level'] == '关键' else 5
        }
        
        triggers.append(trigger)
    
    return triggers


if __name__ == "__main__":
    generate_complete_case()
