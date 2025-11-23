# 📊 数据文件

这个文件夹包含游戏案件的数据文件。

## 📝 文件说明

### case_template.json
**用途：** 案件数据模板

**内容：**
- 案件基本信息（标题、描述、真相）
- 角色信息（姓名、背景、秘密）
- 线索信息（描述、类型、重要性）
- 场景信息（描述、可调查物品）

**使用方法：**
1. 复制此文件作为新案件的起点
2. 修改内容以创建新案件
3. 运行 `python tools/complete_case_generator.py` 生成完整数据

---

### complete_case.json
**用途：** 完整的案件数据（由工具生成）

**内容：**
- 所有 `case_template.json` 的内容
- 自动生成的幕结构
- 自动生成的对话触发器
- 自动生成的幕转换条件

**生成方法：**
```bash
python tools/complete_case_generator.py
```

**导入数据库：**
```bash
python tools/import_to_database.py data/complete_case.json
```

---

## 🎯 案件数据结构

```json
{
  "case": {
    "title": "案件标题",
    "description": "案件描述",
    "truth": "真相",
    "timeline": [...],
    "evidence_chains": [...]
  },
  "characters": [
    {
      "name": "角色名",
      "age": 30,
      "occupation": "职业",
      "personality": "性格",
      "background": "背景",
      "secrets": "秘密",
      "testimony": "证词",
      "is_killer": false
    }
  ],
  "clues": [
    {
      "name": "线索名",
      "description": "描述",
      "clue_type": "物证",
      "importance": 3,
      "discovery_method": "发现方式"
    }
  ],
  "scenes": [
    {
      "name": "场景名",
      "description": "描述",
      "investigable_items": ["物品1", "物品2"]
    }
  ]
}
```

---

## 💡 创建新案件

### 方法1：手动创建

1. 复制 `case_template.json` 为新文件
2. 修改所有内容
3. 运行生成工具

### 方法2：AI生成

1. 使用AI生成案件大纲
2. 填充到模板中
3. 运行优化工具

---

## 🔍 示例案件

当前包含的示例案件：**庄园密探**

- 维多利亚时代背景
- 密室谋杀案
- 2个主要角色（爱丽丝、爱德华）
- 多个NPC（管家、神父、园丁等）
- 15+线索
- 3幕剧情结构

---

## 📋 数据验证

使用测试工具验证数据：

```bash
python tools/test_case_data.py data/complete_case.json
```

检查项：
- ✅ 数据结构完整
- ✅ 引用关系正确
- ✅ 逻辑一致性
- ✅ 必填字段存在
