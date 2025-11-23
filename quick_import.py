import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5433,
    user="postgres",
    password="postgres",
    database="detective_game"
)
cur = conn.cursor()

# 插入案件
cur.execute("""
    INSERT INTO cases (id, title, description, difficulty, case_type, estimated_playtime, background, truth, timeline, evidence_chains, is_active)
    VALUES (2, 'Midnight Manor Murder', 'A mysterious murder case', '中等', '谋杀案', 120, 'Background story', '{}', '[]', '[]', true)
    RETURNING id
""")
case_id = cur.fetchone()[0]
print(f"Case ID: {case_id}")

# 插入角色
cur.execute("""
    INSERT INTO characters (case_id, name, age, gender, occupation, relationship_to_victim, background, case_info, dialogue_style, knowledge_graph)
    VALUES (%s, 'Butler Zhang', 55, 'Male', 'Butler', 'Employee', '{}', '{}', '{}', '{}')
    RETURNING id
""", (case_id,))
char1_id = cur.fetchone()[0]

cur.execute("""
    INSERT INTO characters (case_id, name, age, gender, occupation, relationship_to_victim, background, case_info, dialogue_style, knowledge_graph)
    VALUES (%s, 'Secretary Li', 28, 'Female', 'Secretary', 'Employee', '{}', '{}', '{}', '{}')
    RETURNING id
""", (case_id,))
char2_id = cur.fetchone()[0]

# 插入场景
cur.execute("""
    INSERT INTO scenes (case_id, scene_id, scene_name, description, investigatable_objects)
    VALUES (%s, 'scene_living_room', 'Living Room', 'Crime scene', '[]')
""", (case_id,))

# 插入线索
cur.execute("""
    INSERT INTO clues (case_id, clue_id, clue_name, clue_type, description, importance_level, reliability)
    VALUES (%s, 'clue_wine_glass', 'Wine Glass', '物证', 'A wine glass', '关键', '高')
""", (case_id,))

# 插入幕
cur.execute("""
    INSERT INTO acts (case_id, act_number, act_name, description, objectives, available_scenes, available_characters, available_clues)
    VALUES (%s, 1, 'Crime Scene', 'Initial investigation', ARRAY['Check scene'], ARRAY['scene_living_room'], ARRAY[%s, %s], ARRAY['clue_wine_glass'])
""", (case_id, char1_id, char2_id))

conn.commit()
cur.close()
conn.close()

print("Data imported successfully!")
