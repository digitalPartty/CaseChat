#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库导入工具 - 将转换后的剧本杀数据导入数据库
"""

import json
import psycopg2
from psycopg2.extras import Json
from pathlib import Path
from typing import Dict, List, Any


class DatabaseImporter:
    """数据库导入器"""
    
    def __init__(self, db_config: Dict[str, str]):
        self.db_config = db_config
        self.conn = None
        self.cursor = None
        self.case_id = None
        self.character_id_map = {}  # 角色名 -> 数据库ID
    
    def connect(self):
        """连接数据库"""
        try:
            self.conn = psycopg2.connect(**self.db_config)
            self.cursor = self.conn.cursor()
            print("✓ 数据库连接成功")
        except Exception as e:
            print(f"✗ 数据库连接失败: {e}")
            raise
    
    def close(self):
        """关闭连接"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("✓ 数据库连接已关闭")
    
    def import_case_data(self, json_file: str):
        """导入案件数据"""
        print(f"\n开始导入数据: {json_file}")
        
        # 读取JSON文件
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        try:
            # 1. 导入案件
            self.case_id = self._import_case(data['case'])
            print(f"✓ 案件导入成功，ID: {self.case_id}")
            
            # 2. 导入角色
            self._import_characters(data['characters'])
            print(f"✓ 导入{len(data['characters'])}个角色")
            
            # 3. 导入线索
            self._import_clues(data['clues'])
            print(f"✓ 导入{len(data['clues'])}个线索")
            
            # 4. 导入场景
            self._import_scenes(data['scenes'])
            print(f"✓ 导入{len(data['scenes'])}个场景")
            
            # 5. 导入幕
            self._import_acts(data['acts'])
            print(f"✓ 导入{len(data['acts'])}幕剧情")
            
            # 6. 导入幕转换
            self._import_act_transitions()
            print(f"✓ 导入幕转换条件")
            
            # 7. 导入对话触发器
            self._import_dialogue_triggers(data['dialogue_triggers'])
            print(f"✓ 导入{len(data['dialogue_triggers'])}个对话触发器")
            
            # 提交事务
            self.conn.commit()
            print("\n✓ 所有数据导入成功！")
            
            return self.case_id
            
        except Exception as e:
            self.conn.rollback()
            print(f"\n✗ 导入失败: {e}")
            raise
    
    def _import_case(self, case_data: Dict) -> int:
        """导入案件"""
        sql = """
            INSERT INTO cases (
                title, description, difficulty, case_type,
                estimated_playtime, background, truth, timeline, evidence_chains
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """
        
        self.cursor.execute(sql, (
            case_data['title'],
            case_data['description'],
            case_data['difficulty'],
            case_data['case_type'],
            120,  # estimated_playtime
            case_data['background'],
            Json(case_data['truth']),
            Json(case_data['timeline']),
            Json(case_data['evidence_chains'])
        ))
        
        return self.cursor.fetchone()[0]
    
    def _import_characters(self, characters: List[Dict]):
        """导入角色"""
        sql = """
            INSERT INTO characters (
                case_id, name, age, gender, occupation, relationship_to_victim,
                social_status, appearance, personality, background, case_info,
                dialogue_style, knowledge_graph
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """
        
        for char in characters:
            self.cursor.execute(sql, (
                self.case_id,
                char['name'],
                char['age'],
                char['gender'],
                char['occupation'],
                char['relationship_to_victim'],
                char['social_status'],
                char['appearance'],
                char['personality'],
                Json(char['background']),
                Json(char['case_info']),
                Json(char['dialogue_style']),
                Json(char['knowledge_graph'])
            ))
            
            char_id = self.cursor.fetchone()[0]
            self.character_id_map[char['name']] = char_id
    
    def _import_clues(self, clues: List[Dict]):
        """导入线索"""
        sql = """
            INSERT INTO clues (
                case_id, clue_id, clue_name, clue_type, description,
                location_found, discovery_method, importance_level, reliability,
                related_evidence_chains, contradictions, is_hidden, unlock_conditions
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        for clue in clues:
            self.cursor.execute(sql, (
                self.case_id,
                clue['clue_id'],
                clue['clue_name'],
                clue['clue_type'],
                clue['description'],
                clue.get('location_found', ''),
                clue.get('discovery_method', ''),
                clue.get('importance_level', '一般'),
                clue.get('reliability', '中'),
                clue.get('related_evidence_chains', []),
                clue.get('contradictions', []),
                clue.get('is_hidden', False),
                clue.get('unlock_conditions', '')
            ))
    
    def _import_scenes(self, scenes: List[Dict]):
        """导入场景"""
        sql = """
            INSERT INTO scenes (
                case_id, scene_id, scene_name, scene_type, description,
                connected_scenes, investigatable_objects, special_events, atmosphere
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        for scene in scenes:
            self.cursor.execute(sql, (
                self.case_id,
                scene['scene_id'],
                scene['scene_name'],
                scene['scene_type'],
                scene['description'],
                scene.get('connected_scenes', []),
                Json(scene.get('investigatable_objects', [])),
                scene.get('special_events', []),
                scene.get('atmosphere', '')
            ))
    
    def _import_acts(self, acts: List[Dict]):
        """导入幕"""
        sql = """
            INSERT INTO acts (
                case_id, act_number, act_name, description, objectives,
                available_scenes, available_characters, available_clues, narrative_context, time_period
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        for act in acts:
            # 将角色名转换为ID
            char_names = act.get('available_characters', [])
            char_ids = [self.character_id_map.get(name) for name in char_names if name in self.character_id_map]
            
            self.cursor.execute(sql, (
                self.case_id,
                act['act_number'],
                act['act_name'],
                act['description'],
                act['objectives'],
                act.get('available_scenes', []),
                char_ids,
                act.get('available_clues', []),
                act.get('narrative_context', ''),
                act.get('time_period', '')
            ))
    
    def _import_act_transitions(self):
        """导入幕转换条件"""
        sql = """
            INSERT INTO act_transitions (
                case_id, from_act_number, to_act_number, transition_type,
                conditions, trigger_dialogue
            ) VALUES (%s, %s, %s, %s, %s, %s)
        """
        
        # 第一幕 -> 第二幕
        self.cursor.execute(sql, (
            self.case_id,
            1,
            2,
            '条件触发',
            Json({
                "clues_found": ["clue_001", "clue_002", "clue_003"],
                "min_characters_talked": 2
            }),
            '初步调查已经完成。是时候进行更深入的调查了。'
        ))
        
        # 第二幕 -> 第三幕
        self.cursor.execute(sql, (
            self.case_id,
            2,
            3,
            '条件触发',
            Json({
                "clues_found": ["clue_004", "clue_005"],
                "all_characters_talked": True
            }),
            '你已经掌握了足够的证据。是时候揭露真相了！'
        ))
    
    def _import_dialogue_triggers(self, triggers: List[Dict]):
        """导入对话触发器"""
        sql = """
            INSERT INTO dialogue_triggers (
                case_id, character_id, act_number, trigger_keywords,
                trigger_conditions, unlocked_clue_id, response_template,
                trigger_once, priority
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        for trigger in triggers:
            # 获取角色ID
            char_id = None
            if trigger.get('character_name'):
                char_id = self.character_id_map.get(trigger['character_name'])
            
            self.cursor.execute(sql, (
                self.case_id,
                char_id,
                trigger.get('act_number'),
                trigger['trigger_keywords'],
                Json(trigger.get('trigger_conditions', {})),
                trigger.get('unlocked_clue_id'),
                trigger.get('response_template', ''),
                trigger.get('trigger_once', True),
                trigger.get('priority', 5)
            ))


def main():
    """主函数"""
    import sys
    
    # 数据库配置
    db_config = {
        'host': 'localhost',
        'port': 5433,
        'database': 'detective_game',
        'user': 'postgres',
        'password': 'postgres'  # 使用Docker容器的默认密码
    }
    
    # 获取JSON文件路径
    json_file = 'converted_cases/converted_case.json'
    if len(sys.argv) > 1:
        json_file = sys.argv[1]
    
    print(f"准备导入文件: {json_file}")
    
    # 创建导入器
    importer = DatabaseImporter(db_config)
    
    try:
        # 连接数据库
        importer.connect()
        
        # 导入数据
        case_id = importer.import_case_data(json_file)
        
        print(f"\n{'='*50}")
        print(f"导入成功！案件ID: {case_id}")
        print(f"{'='*50}")
        print("\n下一步：")
        print("1. 使用AI优化角色对话和线索描述")
        print("2. 测试游戏流程")
        print("3. 调整对话触发器和幕转换条件")
        
    finally:
        importer.close()


if __name__ == "__main__":
    main()
