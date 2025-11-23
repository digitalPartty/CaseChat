#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI优化工具 - 使用AI改进转换后的剧本杀内容
"""

import json
from pathlib import Path
from typing import Dict, List, Any
import os


class AIOptimizer:
    """AI内容优化器"""
    
    def __init__(self, json_file: str, ai_client=None):
        self.json_file = Path(json_file)
        self.ai = ai_client  # 你的AI客户端
        self.data = None
        
        # 加载数据
        with open(self.json_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
    
    async def optimize_all(self):
        """优化所有内容"""
        print("开始AI优化...")
        
        # 1. 优化角色
        await self._optimize_characters()
        
        # 2. 优化线索描述
        await self._optimize_clues()
        
        # 3. 生成更多对话触发器
        await self._generate_more_triggers()
        
        # 4. 优化幕描述
        await self._optimize_acts()
        
        # 5. 生成证据链
        await self._generate_evidence_chains()
        
        # 保存优化后的数据
        self._save_optimized_data()
        
        print("✓ AI优化完成！")
    
    async def _optimize_characters(self):
        """优化角色信息"""
        print("\n优化角色信息...")
        
        for i, char in enumerate(self.data['characters']):
            prompt = f"""
基于以下角色的初步信息，生成完整的角色档案：

姓名：{char['name']}
职业：{char['occupation']}
初步背景：{char['background']['history'][:200]}
证词：{char['case_info']['testimony'][:200]}

请生成：
1. 详细的外貌描述（2-3句话）
2. 性格特点（3-5个关键词）
3. 说话风格和语气
4. 3-5个常用语或口头禅
5. 可能的秘密（2-3个）
6. 可疑点（2-3个）

返回JSON格式。
"""
            
            # 调用AI（这里需要你的AI客户端）
            # response = await self.ai.generate(prompt)
            # optimized = json.loads(response)
            
            # 临时：使用默认值
            optimized = {
                "appearance": f"{char['name']}的外貌待AI生成",
                "personality": "待AI生成",
                "dialogue_style": {
                    "tone": "正常",
                    "characteristics": ["待生成"],
                    "example_phrases": ["待生成"]
                },
                "secrets": ["待AI分析"],
                "suspicious_points": ["待AI分析"]
            }
            
            # 更新角色信息
            char['appearance'] = optimized['appearance']
            char['personality'] = optimized['personality']
            char['dialogue_style'] = optimized['dialogue_style']
            char['background']['secrets'] = optimized['secrets']
            char['case_info']['suspicious_points'] = optimized['suspicious_points']
            
            print(f"  ✓ 优化角色: {char['name']}")
    
    async def _optimize_clues(self):
        """优化线索描述"""
        print("\n优化线索描述...")
        
        for clue in self.data['clues']:
            prompt = f"""
优化以下线索的描述，使其更加生动和有用：

线索名称：{clue['clue_name']}
当前描述：{clue['description'][:200]}
类型：{clue['clue_type']}

请生成：
1. 更详细的描述（3-5句话）
2. 这个线索可能指向什么
3. 与哪些角色相关
4. 发现地点建议
5. 重要性评级（关键/重要/一般）

返回JSON格式。
"""
            
            # 临时：保持原样
            print(f"  ✓ 优化线索: {clue['clue_name']}")
    
    async def _generate_more_triggers(self):
        """生成更多对话触发器"""
        print("\n生成额外的对话触发器...")
        
        # 为每个角色和线索的组合生成触发器
        for char in self.data['characters']:
            for clue in self.data['clues'][:5]:  # 只为前5个线索生成
                prompt = f"""
设计一个对话触发器：

角色：{char['name']}（{char['occupation']}）
线索：{clue['clue_name']}

玩家应该问什么问题才能从这个角色那里获得这个线索？
设计3-5个自然的关键词组合。

返回JSON格式。
"""
                
                # 临时：生成简单的触发器
                trigger = {
                    "character_name": char['name'],
                    "act_number": 1,
                    "trigger_keywords": [clue['clue_name'].split('的')[0]],
                    "trigger_conditions": {"min_dialogue_count": 1},
                    "unlocked_clue_id": clue['clue_id'],
                    "response_template": f"{char['name']}提供了关于{clue['clue_name']}的信息",
                    "trigger_once": True,
                    "priority": 5
                }
                
                self.data['dialogue_triggers'].append(trigger)
        
        print(f"  ✓ 新增{len(self.data['characters']) * 5}个触发器")
    
    async def _optimize_acts(self):
        """优化幕描述"""
        print("\n优化幕描述...")
        
        for act in self.data['acts']:
            prompt = f"""
优化第{act['act_number']}幕的描述：

当前描述：{act['description']}
目标：{act['objectives']}

请生成：
1. 更吸引人的幕名称
2. 更详细的剧情背景
3. 玩家应该关注的重点
4. 氛围描述

返回JSON格式。
"""
            
            print(f"  ✓ 优化第{act['act_number']}幕")
    
    async def _generate_evidence_chains(self):
        """生成证据链"""
        print("\n生成证据链...")
        
        prompt = f"""
基于以下线索，生成2-3条证据链：

线索列表：
{[clue['clue_name'] for clue in self.data['clues']]}

每条证据链应该：
1. 包含3-5个相关线索
2. 指向一个结论
3. 有逻辑关联

返回JSON格式。
"""
        
        # 临时：生成简单的证据链
        self.data['case']['evidence_chains'] = {
            "chain_1": {
                "name": "作案时间链",
                "clues": ["clue_001", "clue_002"],
                "conclusion": "确定作案时间"
            },
            "chain_2": {
                "name": "动机链",
                "clues": ["clue_003", "clue_004"],
                "conclusion": "发现作案动机"
            }
        }
        
        print(f"  ✓ 生成{len(self.data['case']['evidence_chains'])}条证据链")
    
    def _save_optimized_data(self):
        """保存优化后的数据"""
        output_file = self.json_file.parent / "optimized_case.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✓ 保存优化后的数据到: {output_file}")
        
        # 生成统计报告
        self._generate_report()
    
    def _generate_report(self):
        """生成优化报告"""
        report = f"""
{'='*60}
优化报告
{'='*60}

案件信息：
  标题：{self.data['case']['title']}
  难度：{self.data['case']['difficulty']}
  类型：{self.data['case']['case_type']}

内容统计：
  角色数量：{len(self.data['characters'])}
  线索数量：{len(self.data['clues'])}
  场景数量：{len(self.data['scenes'])}
  幕数量：{len(self.data['acts'])}
  对话触发器：{len(self.data['dialogue_triggers'])}
  证据链：{len(self.data['case']['evidence_chains'])}

角色列表：
"""
        for char in self.data['characters']:
            report += f"  - {char['name']}（{char['occupation']}）\n"
        
        report += f"\n线索列表：\n"
        for clue in self.data['clues']:
            report += f"  - {clue['clue_name']}（{clue['importance_level']}）\n"
        
        report += f"\n{'='*60}\n"
        
        # 保存报告
        report_file = self.json_file.parent / "optimization_report.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(report)
        print(f"✓ 报告已保存到: {report_file}")


async def main():
    """主函数"""
    optimizer = AIOptimizer('converted_cases/converted_case.json')
    await optimizer.optimize_all()
    
    print("\n下一步：")
    print("1. 查看 optimized_case.json")
    print("2. 运行 import_to_database.py 导入优化后的数据")
    print("3. 测试游戏")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
