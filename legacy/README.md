# 📦 旧版代码

这个文件夹包含项目早期版本的代码，仅供参考。

**⚠️ 注意：** 这些文件已被新的FastAPI + React架构替代，不再维护。

## 📝 文件说明

### game_logic_example.js
**用途：** Node.js版本的游戏逻辑示例

**功能：**
- 对话处理
- 线索触发
- 幕转换

**状态：** 已被 `backend/main.py` 和 `backend/chat_routes.py` 替代

---

### story_generator.js
**用途：** 基础的AI故事生成器

**功能：**
- 生成案件大纲
- 生成角色信息
- 生成线索

**状态：** 已被 `tools/complete_case_generator.py` 替代

---

### story_generator_advanced.js
**用途：** 高级AI故事生成器

**功能：**
- 动态对话生成
- 自适应难度
- 质量检查

**状态：** 功能已集成到 `backend/ai_service.py`

---

## 🔄 迁移说明

如果你想使用旧版代码，需要：

1. 安装Node.js依赖
2. 配置数据库连接
3. 手动集成到新系统

**推荐：** 使用新的FastAPI + React架构，功能更完整。

---

## 📚 参考价值

这些文件可以作为：
- 学习游戏逻辑的参考
- 理解系统演进的历史
- Node.js实现的示例

---

## ⚡ 新系统优势

相比旧版代码，新系统提供：

- ✅ 完整的Web界面
- ✅ 更好的AI集成（LangChain）
- ✅ 现代化的前端（React）
- ✅ RESTful API
- ✅ 更好的状态管理
- ✅ 实时更新
- ✅ 更易维护

---

**建议：** 直接使用新系统，除非有特殊需求。
