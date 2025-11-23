# 🚀 高并发解决方案 - Agent池架构

## 问题分析

### 当前架构的并发瓶颈

**单Agent架构：**
```python
class AIService:
    def __init__(self):
        self.llm = ChatOpenAI()  # 单个LLM实例
```

**瓶颈：**
- 单个LLM实例串行处理请求
- 1000用户同时请求 → 排队等待
- 平均响应时间：500ms
- 最后一个用户等待：500秒（8分钟）❌

---

## 解决方案：Agent池架构

### 方案1：LLM连接池（推荐）⭐⭐⭐⭐⭐

**设计思路：** 创建多个LLM实例，形成连接池

```python
from queue import Queue
import asyncio
from typing import List

class LLMPool:
    """LLM连接池"""
    
    def __init__(self, pool_size: int = 10):
        """
        初始化LLM池
        
        Args:
            pool_size: 池大小（默认10个LLM实例）
        """
        self.pool_size = pool_size
        self.llms: List[ChatOpenAI] = []
        self.available_llms = Queue()
        
        # 创建LLM池
        for i in range(pool_size):
            llm = ChatOpenAI(
                model=os.getenv("OPENAI_MODEL", "gpt-4"),
                temperature=0.7,
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_BASE_URL")
            )
            self.llms.append(llm)
            self.available_llms.put(llm)
        
        print(f"✓ LLM池初始化完成，池大小：{pool_size}")
    
    async def acquire(self) -> ChatOpenAI:
        """获取一个可用的LLM实例"""
        # 从池中获取（如果没有可用的会等待）
        llm = await asyncio.get_event_loop().run_in_executor(
            None, self.available_llms.get
        )
        return llm
    
    def release(self, llm: ChatOpenAI):
        """释放LLM实例回池中"""
        self.available_llms.put(llm)
    
    async def execute(self, messages):
        """执行AI调用（自动管理获取和释放）"""
        llm = await self.acquire()
        try:
            response = await llm.ainvoke(messages)
            return response
        finally:
            self.release(llm)


class AIService:
    """改进的AI服务 - 使用LLM池"""
    
    def __init__(self, pool_size: int = 10):
        self.llm_pool = LLMPool(pool_size=pool_size)
        self.character_memories = {}
    
    async def generate_npc_response(
        self,
        character: Dict,
        player_message: str,
        context: Dict,
        discovered_clues: List[str],
        dialogue_history: List[Dict] = None
    ) -> Dict:
        """生成NPC回应（使用LLM池）"""
        
        # 构建提示词（与之前相同）
        system_prompt = self._build_system_prompt(
            character, context, discovered_clues, dialogue_history
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=player_message)
        ]
        
        # 使用LLM池执行（自动管理并发）
        response = await self.llm_pool.execute(messages)
        
        return {
            "response": response.content.strip(),
            "emotion": "平静",
            "should_trigger_clue": None
        }
```

**性能提升：**
```
单LLM：
- 1000请求 × 500ms = 500秒（8分钟）
- 并发能力：1 QPS

LLM池（10个实例）：
- 1000请求 ÷ 10 = 100批次
- 100批次 × 500ms = 50秒
- 并发能力：10 QPS
- 提升：10倍 ⚡

LLM池（50个实例）：
- 1000请求 ÷ 50 = 20批次
- 20批次 × 500ms = 10秒
- 并发能力：50 QPS
- 提升：50倍 ⚡⚡⚡
```

---

### 方案2：异步队列 + Worker池

**设计思路：** 请求进入队列，多个Worker并发处理

```python
import asyncio
from asyncio import Queue
from typing import List

class WorkerPool:
    """Worker池 - 多个Worker并发处理请求"""
    
    def __init__(self, num_workers: int = 10):
        self.num_workers = num_workers
        self.request_queue = Queue()
        self.workers: List[asyncio.Task] = []
        self.llms: List[ChatOpenAI] = []
        
        # 创建LLM实例
        for i in range(num_workers):
            llm = ChatOpenAI(
                model=os.getenv("OPENAI_MODEL", "gpt-4"),
                temperature=0.7
            )
            self.llms.append(llm)
        
        # 启动Workers
        for i in range(num_workers):
            worker = asyncio.create_task(self._worker(i, self.llms[i]))
            self.workers.append(worker)
        
        print(f"✓ Worker池启动，Worker数量：{num_workers}")
    
    async def _worker(self, worker_id: int, llm: ChatOpenAI):
        """Worker任务 - 持续从队列获取请求并处理"""
        print(f"Worker {worker_id} 启动")
        
        while True:
            try:
                # 从队列获取请求
                request = await self.request_queue.get()
                
                if request is None:  # 停止信号
                    break
                
                messages, future = request
                
                try:
                    # 处理请求
                    response = await llm.ainvoke(messages)
                    future.set_result(response)
                except Exception as e:
                    future.set_exception(e)
                finally:
                    self.request_queue.task_done()
                    
            except Exception as e:
                print(f"Worker {worker_id} 错误: {e}")
    
    async def submit(self, messages) -> asyncio.Future:
        """提交请求到队列"""
        future = asyncio.Future()
        await self.request_queue.put((messages, future))
        return await future
    
    async def shutdown(self):
        """关闭Worker池"""
        # 发送停止信号
        for _ in range(self.num_workers):
            await self.request_queue.put(None)
        
        # 等待所有Worker完成
        await asyncio.gather(*self.workers)
        print("Worker池已关闭")


class AIService:
    """改进的AI服务 - 使用Worker池"""
    
    def __init__(self, num_workers: int = 10):
        self.worker_pool = WorkerPool(num_workers=num_workers)
        self.character_memories = {}
    
    async def generate_npc_response(
        self,
        character: Dict,
        player_message: str,
        context: Dict,
        discovered_clues: List[str],
        dialogue_history: List[Dict] = None
    ) -> Dict:
        """生成NPC回应（使用Worker池）"""
        
        # 构建提示词
        system_prompt = self._build_system_prompt(
            character, context, discovered_clues, dialogue_history
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=player_message)
        ]
        
        # 提交到Worker池
        response = await self.worker_pool.submit(messages)
        
        return {
            "response": response.content.strip(),
            "emotion": "平静",
            "should_trigger_clue": None
        }
```

**优势：**
- ✅ 自动负载均衡
- ✅ 请求排队，不会丢失
- ✅ Worker可以动态扩缩容
- ✅ 监控和统计更容易

---

### 方案3：分布式Agent池（超大规模）

**设计思路：** 多台服务器，每台运行Agent池

```
                    负载均衡器 (Nginx/HAProxy)
                           ↓
        ┌──────────────────┼──────────────────┐
        ↓                  ↓                  ↓
   服务器1              服务器2              服务器3
   ├─ LLM池(10)        ├─ LLM池(10)        ├─ LLM池(10)
   ├─ Worker池         ├─ Worker池         ├─ Worker池
   └─ FastAPI          └─ FastAPI          └─ FastAPI
        ↓                  ↓                  ↓
              共享PostgreSQL数据库
              共享Redis缓存
```

**配置示例：**

```yaml
# docker-compose.yml
version: '3.8'

services:
  # 负载均衡器
  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - backend1
      - backend2
      - backend3
  
  # 后端服务1
  backend1:
    build: ./backend
    environment:
      - WORKER_POOL_SIZE=10
      - DATABASE_URL=postgresql://postgres:password@db:5432/detective_game
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
  
  # 后端服务2
  backend2:
    build: ./backend
    environment:
      - WORKER_POOL_SIZE=10
      - DATABASE_URL=postgresql://postgres:password@db:5432/detective_game
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
  
  # 后端服务3
  backend3:
    build: ./backend
    environment:
      - WORKER_POOL_SIZE=10
      - DATABASE_URL=postgresql://postgres:password@db:5432/detective_game
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
  
  # 数据库
  db:
    image: postgres:14
    environment:
      - POSTGRES_DB=detective_game
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  # Redis缓存
  redis:
    image: redis:7
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

**性能：**
```
3台服务器 × 10个Worker = 30并发
30并发 × 2 QPS = 60 QPS
可支持：60 × 60 = 3600用户/分钟
```

---

## 性能对比

### 并发能力对比

| 方案 | 并发数 | QPS | 1000用户响应时间 | 成本/月 |
|------|--------|-----|-----------------|---------|
| 单LLM | 1 | 1 | 500秒（8分钟）❌ | $10 |
| LLM池(10) | 10 | 10 | 50秒 ✅ | $15 |
| LLM池(50) | 50 | 50 | 10秒 ⭐ | $30 |
| Worker池(10) | 10 | 10 | 50秒 ✅ | $15 |
| 分布式(3×10) | 30 | 60 | 17秒 ⭐⭐ | $50 |
| 分布式(10×10) | 100 | 200 | 5秒 ⭐⭐⭐ | $150 |

### 成本效益分析

**场景1：1000用户同时在线**

```
方案A：单LLM
- 响应时间：500秒 ❌
- 用户体验：极差
- 成本：$10/月
- 结论：不可行

方案B：LLM池(50)
- 响应时间：10秒 ✅
- 用户体验：良好
- 成本：$30/月
- 结论：性价比最高 ⭐

方案C：分布式(3×10)
- 响应时间：17秒 ✅
- 用户体验：良好
- 成本：$50/月
- 结论：可扩展性好
```

**场景2：10000用户同时在线**

```
方案A：LLM池(50)
- 响应时间：100秒 ❌
- 用户体验：差
- 成本：$30/月
- 结论：不够用

方案B：分布式(10×10)
- 响应时间：50秒 ⚠️
- 用户体验：可接受
- 成本：$150/月
- 结论：勉强可用

方案C：分布式(20×20)
- 响应时间：25秒 ✅
- 用户体验：良好
- 成本：$300/月
- 结论：推荐 ⭐
```

---

## 实施建议

### 阶段1：小规模（<100用户）

**方案：** 单LLM（当前架构）

```python
# 无需修改，当前架构足够
class AIService:
    def __init__(self):
        self.llm = ChatOpenAI()
```

**成本：** $10/月  
**响应时间：** <1秒  
**结论：** 完全够用 ✅

---

### 阶段2：中等规模（100-1000用户）

**方案：** LLM连接池

```python
# backend/ai_service.py
class AIService:
    def __init__(self):
        # 创建LLM池（10个实例）
        self.llm_pool = LLMPool(pool_size=10)
        self.character_memories = {}

# backend/.env
WORKER_POOL_SIZE=10  # 配置池大小
```

**成本：** $15-30/月  
**响应时间：** <5秒  
**实施时间：** 1天  
**结论：** 推荐 ⭐⭐⭐

---

### 阶段3：大规模（1000-10000用户）

**方案：** Worker池 + Redis缓存

```python
# backend/ai_service.py
class AIService:
    def __init__(self):
        # Worker池
        self.worker_pool = WorkerPool(num_workers=50)
        
        # Redis缓存
        self.redis = redis.Redis(
            host=os.getenv('REDIS_HOST'),
            port=6379
        )

# docker-compose.yml
services:
  backend:
    environment:
      - WORKER_POOL_SIZE=50
  
  redis:
    image: redis:7
```

**成本：** $50-100/月  
**响应时间：** <10秒  
**实施时间：** 3天  
**结论：** 推荐 ⭐⭐⭐⭐

---

### 阶段4：超大规模（>10000用户）

**方案：** 分布式Agent池

```yaml
# 部署架构
负载均衡器
├─ 后端服务器1 (10 Workers)
├─ 后端服务器2 (10 Workers)
├─ 后端服务器3 (10 Workers)
├─ 后端服务器4 (10 Workers)
└─ 后端服务器5 (10 Workers)

共享资源
├─ PostgreSQL主从集群
├─ Redis集群
└─ 对象存储(S3)
```

**成本：** $200-500/月  
**响应时间：** <5秒  
**实施时间：** 1-2周  
**结论：** 企业级方案 ⭐⭐⭐⭐⭐

---

## 代码实现

### 完整的LLM池实现

```python
# backend/llm_pool.py
import asyncio
from queue import Queue, Empty
from typing import Optional
from langchain_openai import ChatOpenAI
import os
import time

class LLMPool:
    """LLM连接池 - 支持高并发"""
    
    def __init__(self, pool_size: int = 10, max_wait_time: int = 30):
        """
        初始化LLM池
        
        Args:
            pool_size: 池大小
            max_wait_time: 最大等待时间（秒）
        """
        self.pool_size = pool_size
        self.max_wait_time = max_wait_time
        self.available_llms = Queue(maxsize=pool_size)
        self.stats = {
            'total_requests': 0,
            'active_requests': 0,
            'failed_requests': 0,
            'avg_response_time': 0
        }
        
        # 创建LLM实例
        print(f"正在初始化LLM池，大小：{pool_size}...")
        for i in range(pool_size):
            llm = ChatOpenAI(
                model=os.getenv("OPENAI_MODEL", "gpt-4"),
                temperature=0.7,
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_BASE_URL"),
                timeout=30
            )
            self.available_llms.put(llm)
            print(f"  LLM {i+1}/{pool_size} 初始化完成")
        
        print(f"✓ LLM池初始化完成")
    
    async def acquire(self) -> Optional[ChatOpenAI]:
        """获取一个可用的LLM实例"""
        start_time = time.time()
        
        while time.time() - start_time < self.max_wait_time:
            try:
                # 尝试获取（非阻塞）
                llm = self.available_llms.get_nowait()
                return llm
            except Empty:
                # 池中没有可用的，等待100ms后重试
                await asyncio.sleep(0.1)
        
        # 超时
        raise TimeoutError(f"等待LLM实例超时（{self.max_wait_time}秒）")
    
    def release(self, llm: ChatOpenAI):
        """释放LLM实例回池中"""
        try:
            self.available_llms.put_nowait(llm)
        except:
            # 池已满，忽略
            pass
    
    async def execute(self, messages, timeout: int = 30):
        """
        执行AI调用
        
        Args:
            messages: 消息列表
            timeout: 超时时间（秒）
        
        Returns:
            AI响应
        """
        llm = None
        start_time = time.time()
        
        try:
            # 统计
            self.stats['total_requests'] += 1
            self.stats['active_requests'] += 1
            
            # 获取LLM实例
            llm = await self.acquire()
            
            # 执行调用
            response = await asyncio.wait_for(
                llm.ainvoke(messages),
                timeout=timeout
            )
            
            # 更新统计
            response_time = time.time() - start_time
            self.stats['avg_response_time'] = (
                (self.stats['avg_response_time'] * (self.stats['total_requests'] - 1) + response_time)
                / self.stats['total_requests']
            )
            
            return response
            
        except Exception as e:
            self.stats['failed_requests'] += 1
            raise e
            
        finally:
            self.stats['active_requests'] -= 1
            if llm:
                self.release(llm)
    
    def get_stats(self) -> dict:
        """获取统计信息"""
        return {
            **self.stats,
            'pool_size': self.pool_size,
            'available': self.available_llms.qsize(),
            'in_use': self.pool_size - self.available_llms.qsize()
        }
```

### 修改AI服务使用LLM池

```python
# backend/ai_service.py
from llm_pool import LLMPool

class AIService:
    def __init__(self, pool_size: int = None):
        """初始化AI服务"""
        # 从环境变量读取池大小
        if pool_size is None:
            pool_size = int(os.getenv("LLM_POOL_SIZE", "10"))
        
        # 创建LLM池
        self.llm_pool = LLMPool(pool_size=pool_size)
        self.character_memories = {}
        
        print(f"✓ AI服务初始化完成，LLM池大小：{pool_size}")
    
    async def generate_npc_response(
        self,
        character: Dict,
        player_message: str,
        context: Dict,
        discovered_clues: List[str],
        dialogue_history: List[Dict] = None
    ) -> Dict:
        """生成NPC回应（使用LLM池）"""
        
        # 构建提示词（与之前相同）
        system_prompt = self._build_system_prompt(
            character, context, discovered_clues, dialogue_history
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=player_message)
        ]
        
        try:
            # 使用LLM池执行
            response = await self.llm_pool.execute(messages)
            content = response.content.strip()
        except TimeoutError:
            content = f"（{character['name']}思考了很久...）抱歉，我需要更多时间思考。"
        except Exception as e:
            print(f"AI调用失败: {e}")
            content = f"（{character['name']}沉默地看着你）"
        
        return {
            "response": content,
            "emotion": "平静",
            "should_trigger_clue": None
        }
    
    def get_pool_stats(self) -> dict:
        """获取LLM池统计信息"""
        return self.llm_pool.get_stats()
```

### 添加监控端点

```python
# backend/main.py
@app.get("/stats/llm-pool")
async def get_llm_pool_stats():
    """获取LLM池统计信息"""
    from ai_service import ai_service
    return ai_service.get_pool_stats()
```

### 配置文件

```bash
# backend/.env
# LLM池配置
LLM_POOL_SIZE=10  # 池大小（根据并发需求调整）

# 数据库连接池
DB_POOL_MIN_SIZE=5
DB_POOL_MAX_SIZE=20
```

---

## 监控和优化

### 监控指标

```python
# 实时监控
stats = ai_service.get_pool_stats()

{
    'pool_size': 10,           # 池大小
    'available': 7,            # 可用实例数
    'in_use': 3,               # 使用中实例数
    'total_requests': 1523,    # 总请求数
    'active_requests': 3,      # 活跃请求数
    'failed_requests': 12,     # 失败请求数
    'avg_response_time': 0.8   # 平均响应时间（秒）
}
```

### 自动扩缩容

```python
class AutoScalingLLMPool(LLMPool):
    """支持自动扩缩容的LLM池"""
    
    async def auto_scale(self):
        """根据负载自动调整池大小"""
        stats = self.get_stats()
        
        # 如果使用率>80%，扩容
        usage_rate = stats['in_use'] / stats['pool_size']
        if usage_rate > 0.8 and stats['pool_size'] < 50:
            await self.scale_up(5)
        
        # 如果使用率<20%，缩容
        elif usage_rate < 0.2 and stats['pool_size'] > 10:
            await self.scale_down(5)
```

---

## 总结

### 推荐方案

**1000用户同时在线：**
- ✅ **LLM连接池（10-50个实例）**
- 成本：$15-30/月
- 响应时间：<10秒
- 实施难度：低
- **结论：最佳方案 ⭐⭐⭐⭐⭐**

**10000用户同时在线：**
- ✅ **分布式Agent池（3-5台服务器）**
- 成本：$150-300/月
- 响应时间：<5秒
- 实施难度：中
- **结论：推荐方案 ⭐⭐⭐⭐**

### 关键优势

1. **保持单Agent架构优势**
   - ✅ 代码简单
   - ✅ 易于维护
   - ✅ 灵活扩展

2. **解决并发瓶颈**
   - ✅ 10-50倍性能提升
   - ✅ 支持1000+并发
   - ✅ 响应时间<10秒

3. **成本可控**
   - ✅ 按需扩容
   - ✅ 比多Agent便宜
   - ✅ 性价比高

### 实施步骤

1. **第一步：** 实现LLM连接池（1天）
2. **第二步：** 添加监控（半天）
3. **第三步：** 压力测试（1天）
4. **第四步：** 根据需求扩容（按需）

**结论：** 通过Agent池完全可以支持高并发，且保持架构优势！✅
