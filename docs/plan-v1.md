# AI Workflow — Plan v1

> v1 是快速 MVP，用自写引擎 + 内存模拟先跑通。v2 再升级到 LangChain + LangGraph + ChromaDB。

## 目标

把 Dify 低代码实现，重新用纯代码实现一版 demo。

---

## 架构

```
用户 → FastAPI → [聊天 | 工作流引擎 | RAG检索]
                    ↓           ↓           ↓
                  LLM API    DAG执行器    向量检索(内存模拟)
```

三条核心链路：

1. **Chat** — 用户提问 → LLM 流式回答（SSE）
2. **Workflow** — 用户提交工作流 → DAG 引擎按节点顺序执行 → 返回各节点结果
3. **RAG** — 用户查询知识库 → 检索相关文档片段 → 拼接上下文 → LLM 生成回答

---

## 目录结构

```
ai-workflow/
├── app/
│   ├── main.py               # FastAPI 入口 + 路由注册
│   ├── api/
│   │   ├── chat.py           # POST /api/chat — 流式对话
│   │   ├── workflow.py       # POST /api/workflow/run — 执行工作流
│   │   └── knowledge.py      # POST /api/knowledge/query — RAG查询
│   ├── core/
│   │   ├── llm.py            # LLM 调用封装（OpenAI 兼容接口）
│   │   ├── workflow_engine.py # DAG 工作流引擎（核心）
│   │   └── rag.py             # RAG pipeline（切片 + 检索 + 生成）
│   ├── models/
│   │   └── schemas.py        # Pydantic 请求/响应模型
│   └── data/
│       └── sample_docs.json  # 示例知识库文档（工单规则）
├── frontend/
│   └── index.html            # 单页面工作台（聊天 + 工作流状态）
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## 实现步骤

### Step 1: 项目骨架 + FastAPI 入口

- requirements.txt（fastapi, uvicorn, httpx, pydantic, python-dotenv）
- app/main.py：创建 app，注册路由，健康检查端点
- .env.example：LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
- 跑通 `uvicorn app.main:app --reload`

### Step 2: LLM 调用封装

- app/core/llm.py：
  - `LLMClient` 类，封装 OpenAI 兼容 API 调用
  - `chat_stream()` — 流式返回（SSE）
  - `chat()` — 普通返回
- 用 httpx.AsyncClient 直接调，不引入 openai SDK（更显底层原理）

### Step 3: Chat API

- app/api/chat.py：
  - POST /api/chat — 接收消息，SSE 流式返回
  - 用 FastAPI StreamingResponse + httpx 流式转发
- 验证：curl 测试流式响应

### Step 4: 工作流引擎 — 核心亮点

- app/core/workflow_engine.py：
  - `WorkflowEngine` 类
  - 支持节点类型：llm（LLM调用）、transform（数据转换）、condition（条件分支）
  - 拓扑排序执行 DAG，串行节点逐步执行
  - 每个节点输出作为下一个节点的输入
  - 节点状态追踪：pending → running → success/failed
- app/api/workflow.py：
  - POST /api/workflow/run — 提交工作流定义，返回执行结果
  - GET /api/workflow/{id}/status — 查询执行状态

### Step 5: RAG Pipeline

- app/core/rag.py：
  - `RAGEngine` 类
  - `index_docs()` — 文档切片（按段落切），生成模拟 embedding，存内存
  - `query()` — 关键词匹配检索（模拟向量检索），拼接上下文，调 LLM 生成
- app/data/sample_docs.json — 3-5 条工单规则示例文档
- app/api/knowledge.py：
  - POST /api/knowledge/index — 索引文档
  - POST /api/knowledge/query — RAG 查询

### Step 6: 前端工作台

- frontend/index.html：
  - 左侧：聊天窗口（EventSource 接 SSE）
  - 右侧：工作流节点状态可视化
  - 纯 HTML + CSS + 原生 JS，不引入框架
  - 能跑、能看、能演示就行

### Step 7: Docker + 部署

- Dockerfile（Python 3.11-slim）
- docker-compose.yml（app + redis，redis 给工作流状态用）
- README.md（项目说明 + 启动方式）

### Step 8: 收尾

- 确认所有接口能跑通
- 同步项目文档和说明

---

## Out of Scope

- 真实向量数据库 — 内存模拟，生产环境换 Milvus/Chroma
- LangChain — v1 直接写 pipeline 更清楚，v2 改用 LangChain
- 用户认证 — 非核心
- 复杂前端 — 单页 HTML 够演示
- Redis — 用内存 dict 替代状态存储，架构预留接口

---

## 设计决策

| 模块 | 实现 | 设计意图 |
|---|---|---|
| 大模型调用 | llm.py | 流式调用、SSE、错误重试、token 管理 |
| DAG 工作流引擎 | workflow_engine.py | 拓扑排序、节点状态机、条件分支 |
| 知识库检索 | rag.py | 文档切片策略、检索质量、上下文窗口控制 |
| Agent 编排 | workflow + chat 联动 | ReAct 循环、Tool Calling |
| API 设计 | schemas.py | 接口设计、Pydantic 校验、前后端联调 |

---

## 技术选型理由

- **FastAPI**：异步原生、自动文档、Pydantic 类型校验，Python 后端首选
- **httpx 直接调 LLM API**：比 openai SDK 更轻量，流式原理更透明
- **自写 DAG 引擎**：比 LangGraph 更透明，架构更清晰
- **内存模拟向量检索**：避免引入重依赖，生产环境换 Milvus