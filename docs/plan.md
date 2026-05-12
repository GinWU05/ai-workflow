# AI Workflow — Plan

## 目标

把「工单智能问数平台」从 Dify 低代码实现，用 **LangChain + LangGraph** 纯代码重写一版。

这 demo 是长期活的，不是一次性交差。小步快走，每个版本都能跑、能演示。

---

## 技术栈

- **后端**：FastAPI + Python 3.14.4
- **LLM 编排**：LangChain（chat model、embeddings、output parser）
- **工作流引擎**：LangGraph（替代 Dify 工作流，核心亮点）
- **向量数据库**：PostgreSQL + pgvector（关系型 + 向量检索合一）
- **Embeddings**：OpenAI 兼容接口（或本地模型）
- **前端**：React + Vite

---

## 版本迭代计划

### v0.1 — 能聊天

最小可跑版本：FastAPI + LangChain + SSE 流式对话。

```
用户 → /api/chat → LangChain ChatModel → SSE 流式返回
```

交付物：
- FastAPI 项目骨架，路由注册
- LangChain ChatModel 封装（支持 OpenAI 兼容接口）
- SSE 流式接口
- .env 配置（LLM_API_KEY, LLM_BASE_URL, LLM_MODEL）
- curl 测试通过

验收：`curl -N http://localhost:8000/api/chat -d '{"message":"你好"}'` 流式输出。

---

### v0.2 — 有记忆的对话

加上对话记忆，让 chat 能记住上下文。

```
用户 → /api/chat → LangChain ConversationChain → SSE 流式返回
                        ↑
                  ConversationBufferMemory
```

交付物：
- 对话记忆（内存版，不接 Redis）
- 会话管理：创建 / 获取 / 清除
- 接口：POST /api/chat/sessions, GET /api/chat/sessions/{id}

验收：多轮对话能记住之前聊的内容。

---

### v0.3 — RAG 知识库

加入文档检索增强，实现知识库的纯代码方案。

```
用户提问 → /api/knowledge/query
              ↓
         文档切片(RecursiveCharacterTextSplitter)
              ↓
         Embedding → 存入 PostgreSQL (pgvector)
              ↓
         检索相关片段 → 拼接上下文 → LLM 生成回答
```

交付物：
- 文档切片：RecursiveCharacterTextSplitter
- Embedding 生成：OpenAI 兼容 embedding 接口
- PostgreSQL (pgvector) 向量存储与持久化
- 示例文档：3-5 条工单规则（JSON 或 Markdown）
- 接口：
  - POST /api/knowledge/index — 索引文档
  - POST /api/knowledge/query — RAG 查询
  - GET /api/knowledge/status — 索引状态

验收：问工单相关问题，能从知识库检索并生成回答。

---

### v0.4 — LangGraph 工作流引擎

这是整个项目最有分量的部分，替代 Dify 工作流编排。

```
用户 → /api/workflow/run → LangGraph StateGraph
                               ↓
                    [输入节点] → [RAG检索] → [LLM分析] → [输出节点]
                                                  ↓ (条件分支)
                                            [需要追问?]
                                           /            \
                                        是               否
                                    [追问节点]        [总结节点]
```

交付物：
- LangGraph StateGraph 定义工作流
- 节点类型：
  - `input` — 接收用户输入
  - `rag_search` — 调用 RAG 引擎检索
  - `llm_analyze` — LLM 分析生成
  - `condition` — 条件判断（是否需要追问）
  - `summarize` — 结果总结
  - `ask_followup` — 追问用户
- 工作流状态持久化（内存版）
- 接口：
  - POST /api/workflow/run — 执行工作流
  - POST /api/workflow/{id}/continue — 继续工作流（回答追问）
  - GET /api/workflow/{id}/status — 查询状态

验收：提交工单分析请求，工作流按节点逐步执行，条件分支生效。

---

### v0.5 — Agent 模式

在 LangGraph 基础上加 Tool Calling，让 Agent 能自主决定调什么工具。

```
用户 → /api/agent/chat → LangGraph ReAct Agent
                            ↓
                     [Thought → Action → Observation] 循环
                            ↓
                    工具选择：RAG检索 | 数据查询 | 直接回答
```

交付物：
- LangGraph ReAct Agent 定义
- 工具注册：
  - `knowledge_search` — 知识库检索
  - `data_query` — 模拟数据查询（工单统计）
  - `direct_answer` — 直接 LLM 回答
- Agent 能根据问题自主选择工具

验收：不同类型的问题（规则问答 / 数据查询 / 闲聊），Agent 能选对工具。

---

### v0.6 — 前端工作台

React 单页应用，能交互演示。

交付物：
- 聊天界面（SSE 流式显示）
- 知识库管理（索引 / 查询）
- 工作流状态可视化（节点执行进度）
- 技术栈：React + Vite + TailwindCSS

验收：浏览器打开能完整演示所有功能。

---

### v0.7 — Docker 部署 + 文档

交付物：
- Dockerfile
- docker-compose.yml（app + PostgreSQL with pgvector）
- README.md（架构图、启动方式、接口文档）
- 同步项目文档和说明

---

## 目录结构

```
ai-workflow/
├── app/
│   ├── main.py                  # FastAPI 入口
│   ├── config.py                # 配置管理
│   ├── api/
│   │   ├── chat.py              # 对话接口
│   │   ├── workflow.py          # 工作流接口
│   │   ├── knowledge.py         # 知识库接口
│   │   └── agent.py             # Agent 接口
│   ├── core/
│   │   ├── llm.py               # LLM 封装（LangChain ChatModel）
│   │   ├── memory.py             # 对话记忆管理
│   │   ├── rag.py               # RAG pipeline（LangChain + pgvector）
│   │   ├── workflow.py           # LangGraph 工作流定义
│   │   └── agent.py              # LangGraph ReAct Agent
│   ├── models/
│   │   └── schemas.py            # Pydantic 模型
│   └── data/
│       └── sample_docs/         # 示例知识库文档
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   │   ├── Chat.tsx          # 聊天窗口
│   │   │   ├── Knowledge.tsx     # 知识库管理
│   │   │   └── Workflow.tsx       # 工作流可视化
│   │   └── api/
│   │       └── client.ts         # API 调用封装
│   ├── package.json
│   └── vite.config.ts
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml          # 项目元数据与直接依赖
├── uv.lock                 # 完整依赖锁定文件
├── .python-version         # 项目 Python 版本
├── .env.example
├── README.md
└── README-zh.md
```

---

## 依赖管理

- 使用 `pyproject.toml` 维护直接依赖。
- 使用 `uv.lock` 锁定完整依赖树。
- 不维护 `requirements.txt`；如部署平台需要，再用 `uv export` 生成。
- 开发启动统一使用 `uv sync` 和 `uv run`，不手动维护虚拟环境安装步骤。

---

## 设计决策

- **大模型能力接入**：`core/llm.py` — 流式调用原理、token 计算、错误重试策略
- **LangGraph 工作流引擎**：`core/workflow.py` — DAG 拓扑排序执行、状态管理、条件分支
- **RAG 知识库检索**：`core/rag.py` — 文档切片策略、embedding 选型、检索质量优化
- **ReAct Agent**：`core/agent.py` — Tool Calling、多轮推理循环、工具自主选择
- **API 接口设计**：`schemas.py` + `api/` — Pydantic 类型校验、结构化输出
- **前端工作台**：`frontend/` — SSE 流式渲染、工作流状态可视化

---

## Out of Scope

- 用户认证 — 非核心
- 分布式数据库 — PostgreSQL + 内存够用
- 水平扩展 — 单机 demo 足够

---

## 开发原则

- 每个版本独立可跑，不依赖未完成的功能
- LangChain 组件优先用官方推荐方式，方便讲清原理
- 配置外置（.env），不硬编码 API key
- 代码结构清晰，每个模块职责单一