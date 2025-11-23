"""
测试 Gemini Context Caching 功能
"""

import asyncio
import os
from dotenv import load_dotenv
from gemini_cache_service import GeminiCacheService

load_dotenv()

# 测试角色数据
TEST_CHARACTER = {
    "id": 999,
    "name": "测试角色",
    "occupation": "侦探",
    "age": 35,
    "personality": "冷静、理性",
    "background": {
        "history": "一位经验丰富的私家侦探，擅长推理和观察。",
        "secrets": ["曾经错判过一个案件", "对某个嫌疑人有特殊感情"]
    },
    "dialogue_style": {
        "tone": "专业、简洁",
        "example_phrases": ["让我想想", "这很有意思", "证据呢？"]
    },
    "case_info": {
        "is_killer": False,
        "testimony": "案发时我在办公室整理文件。",
        "suspicious_points": ["证词中的时间有矛盾"]
    }
}

TEST_CASE = {
    "title": "神秘庄园谋杀案",
    "description": "一起发生在古老庄园的谋杀案"
}

async def test_basic_functionality():
    """测试基本功能"""
    print("=" * 50)
    print("测试 1: 基本功能测试")
    print("=" * 50)
    
    try:
        service = GeminiCacheService()
        print("✅ 服务初始化成功")
        
        # 测试创建缓存
        print("\n创建角色缓存...")
        cache = await service.get_or_create_character_cache(TEST_CHARACTER, TEST_CASE)
        print(f"✅ 缓存创建成功: {cache.name}")
        
        # 测试生成回应
        print("\n生成第一次回应...")
        context = {
            "act_name": "第一幕：初次见面",
            "narrative_context": "你来到了庄园，见到了这位侦探。",
            "player_id": "test_player_001"
        }
        
        response1 = await service.generate_npc_response(
            character=TEST_CHARACTER,
            player_message="你好，请问你是谁？",
            context=context,
            discovered_clues=[],
            case_info=TEST_CASE
        )
        
        print(f"✅ 回应生成成功:")
        print(f"   {response1['response']}")
        
        # 测试第二次对话（应该使用缓存）
        print("\n生成第二次回应（使用缓存）...")
        response2 = await service.generate_npc_response(
            character=TEST_CHARACTER,
            player_message="案发时你在哪里？",
            context=context,
            discovered_clues=["血迹", "凶器"],
            case_info=TEST_CASE
        )
        
        print(f"✅ 回应生成成功:")
        print(f"   {response2['response']}")
        
        # 测试对话记忆
        print("\n生成第三次回应（测试记忆）...")
        response3 = await service.generate_npc_response(
            character=TEST_CHARACTER,
            player_message="你刚才说你在办公室，能详细说说吗？",
            context=context,
            discovered_clues=["血迹", "凶器"],
            case_info=TEST_CASE
        )
        
        print(f"✅ 回应生成成功:")
        print(f"   {response3['response']}")
        
        print("\n✅ 基本功能测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_cache_reuse():
    """测试缓存复用"""
    print("\n" + "=" * 50)
    print("测试 2: 缓存复用测试")
    print("=" * 50)
    
    try:
        service = GeminiCacheService()
        
        # 第一次创建缓存
        print("\n第一次获取缓存...")
        cache1 = await service.get_or_create_character_cache(TEST_CHARACTER, TEST_CASE)
        cache1_name = cache1.name
        print(f"✅ 缓存名称: {cache1_name}")
        
        # 第二次应该复用缓存
        print("\n第二次获取缓存（应该复用）...")
        cache2 = await service.get_or_create_character_cache(TEST_CHARACTER, TEST_CASE)
        cache2_name = cache2.name
        print(f"✅ 缓存名称: {cache2_name}")
        
        if cache1_name == cache2_name:
            print("✅ 缓存复用成功！")
            return True
        else:
            print("❌ 缓存未复用（创建了新缓存）")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

async def test_multiple_characters():
    """测试多角色缓存"""
    print("\n" + "=" * 50)
    print("测试 3: 多角色缓存测试")
    print("=" * 50)
    
    try:
        service = GeminiCacheService()
        
        # 创建第二个测试角色
        character2 = TEST_CHARACTER.copy()
        character2["id"] = 998
        character2["name"] = "另一个角色"
        
        # 为两个角色创建缓存
        print("\n为角色 1 创建缓存...")
        cache1 = await service.get_or_create_character_cache(TEST_CHARACTER, TEST_CASE)
        print(f"✅ 角色 1 缓存: {cache1.name}")
        
        print("\n为角色 2 创建缓存...")
        cache2 = await service.get_or_create_character_cache(character2, TEST_CASE)
        print(f"✅ 角色 2 缓存: {cache2.name}")
        
        if cache1.name != cache2.name:
            print("✅ 多角色缓存独立！")
            return True
        else:
            print("❌ 缓存冲突（两个角色使用了同一个缓存）")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

async def test_cache_clearing():
    """测试缓存清除"""
    print("\n" + "=" * 50)
    print("测试 4: 缓存清除测试")
    print("=" * 50)
    
    try:
        service = GeminiCacheService()
        
        # 创建缓存
        print("\n创建缓存...")
        await service.get_or_create_character_cache(TEST_CHARACTER, TEST_CASE)
        print(f"✅ 当前缓存数量: {len(service.character_caches)}")
        
        # 清除特定角色缓存
        print("\n清除角色缓存...")
        service.clear_character_cache(TEST_CHARACTER["id"])
        print(f"✅ 清除后缓存数量: {len(service.character_caches)}")
        
        if len(service.character_caches) == 0:
            print("✅ 缓存清除成功！")
            return True
        else:
            print("❌ 缓存未清除")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

async def main():
    """运行所有测试"""
    print("\n" + "=" * 50)
    print("Gemini Context Caching 测试套件")
    print("=" * 50)
    
    # 检查 API Key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ 错误: 未找到 GOOGLE_API_KEY")
        print("请在 backend/.env 中设置 GOOGLE_API_KEY")
        return
    
    print(f"✅ API Key 已配置: {api_key[:10]}...")
    
    # 运行测试
    results = []
    
    results.append(await test_basic_functionality())
    results.append(await test_cache_reuse())
    results.append(await test_multiple_characters())
    results.append(await test_cache_clearing())
    
    # 总结
    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    passed = sum(results)
    total = len(results)
    print(f"通过: {passed}/{total}")
    
    if passed == total:
        print("✅ 所有测试通过！Gemini Caching 工作正常！")
    else:
        print(f"❌ {total - passed} 个测试失败")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    asyncio.run(main())
