#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试案件数据 - 验证生成的数据是否完整
"""

import json


def test_case_data(json_file="complete_case.json"):
    """测试案件数据"""
    
    print("="*60)
    print("案件数据测试")
    print("="*60)
    
    # 读取数据
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"\n✓ 成功读取: {json_file}\n")
    
    # 测试案件信息
    print("【案件信息】")
    print(f"  标题: {data['case']['title']}")
    print(f"  描述: {data['case']['description']}")
    print(f"  难度: {data['case']['difficulty']}")
    print(f"  凶手: {data['case']['truth']['killer']}")
    print(f"  动机: {data['case']['truth']['motive']}")
    
    # 测试角色
    print(f"\n【角色列表】({len(data['characters'])}个)")
    for char in data['characters']:
        killer_mark = " ⚠️ 凶手" if char['case_info']['is_killer'] else ""
        print(f"  - {char['name']}（{char['age']}岁，{char['occupation']}）{killer_mark}")
        print(f"    性格: {char['personality'][:30]}...")
        print(f"    证词: {char['case_info']['testimony'][:40]}...")
    
    # 测试线索
    print(f"\n【线索列表】({len(data['clues'])}个)")
    for clue in data['clues']:
        hidden = " 🔒 隐藏" if clue['is_hidden'] else ""
        print(f"  - {clue['clue_name']} ({clue['importance_level']}){hidden}")
        print(f"    描述: {clue['description'][:50]}...")
    
    # 测试场景
    print(f"\n【场景列表】({len(data['scenes'])}个)")
    for scene in data['scenes']:
        print(f"  - {scene['scene_name']} ({scene['scene_type']})")
        print(f"    氛围: {scene['atmosphere']}")
    
    # 测试幕结构
    print(f"\n【幕结构】({len(data['acts'])}幕)")
    for act in data['acts']:
        print(f"  第{act['act_number']}幕: {act['act_name']}")
        print(f"    目标: {', '.join(act['objectives'])}")
        print(f"    可用线索: {len(act['available_clues'])}个")
    
    # 测试对话触发器
    print(f"\n【对话触发器】({len(data['dialogue_triggers'])}个)")
    for trigger in data['dialogue_triggers']:
        char_name = trigger['character_name'] or "任何角色"
        print(f"  - 第{trigger['act_number']}幕 | {char_name}")
        print(f"    关键词: {', '.join(trigger['trigger_keywords'][:3])}")
        print(f"    解锁: {trigger['unlocked_clue_id']}")
    
    # 测试证据链
    print(f"\n【证据链】({len(data['case']['evidence_chains'])}条)")
    for chain_id, chain in data['case']['evidence_chains'].items():
        print(f"  - {chain['name']}")
        print(f"    线索: {', '.join(chain['clues'])}")
        print(f"    结论: {chain['conclusion']}")
    
    # 统计信息
    print(f"\n{'='*60}")
    print("数据完整性检查")
    print(f"{'='*60}")
    
    checks = []
    
    # 检查1: 所有角色都有完整信息
    for char in data['characters']:
        if not char.get('appearance') or char['appearance'] == '待补充':
            checks.append(f"❌ 角色 {char['name']} 缺少外貌描述")
        else:
            checks.append(f"✓ 角色 {char['name']} 信息完整")
    
    # 检查2: 所有线索都有描述
    for clue in data['clues']:
        if not clue.get('description') or len(clue['description']) < 10:
            checks.append(f"❌ 线索 {clue['clue_name']} 缺少描述")
        else:
            checks.append(f"✓ 线索 {clue['clue_name']} 描述完整")
    
    # 检查3: 对话触发器覆盖所有线索
    triggered_clues = set(t['unlocked_clue_id'] for t in data['dialogue_triggers'])
    all_clues = set(c['clue_id'] for c in data['clues'])
    missing_triggers = all_clues - triggered_clues
    
    if missing_triggers:
        checks.append(f"⚠️  以下线索没有对话触发器: {', '.join(missing_triggers)}")
    else:
        checks.append(f"✓ 所有线索都有对话触发器")
    
    # 显示检查结果
    for check in checks:
        print(f"  {check}")
    
    print(f"\n{'='*60}")
    print("测试完成！")
    print(f"{'='*60}")
    
    # 总结
    total_checks = len(checks)
    passed_checks = sum(1 for c in checks if c.startswith('✓'))
    
    print(f"\n通过: {passed_checks}/{total_checks}")
    
    if passed_checks == total_checks:
        print("\n🎉 数据完整，可以导入数据库！")
        print(f"\n下一步: python import_to_database.py {json_file}")
    else:
        print("\n⚠️  数据有些问题，建议检查后再导入")
    
    return data


if __name__ == "__main__":
    test_case_data()
