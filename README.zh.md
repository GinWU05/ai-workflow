r# AI Workflow

工单智能问数平台 — 从 Dify 低代码迁移到 **LangChain + LangGraph** 纯代码实现。

小步迭代，每个版本独立可跑、可演示。

中文 | [English](README.md)

## 技术栈

- **后端**：FastAPI + Python 3.14.4
- **LLM 编排**：LangChain（chat model、embeddings、output parser）
- **工作流引擎**：LangGraph（替代 Dify 工作流，核心亮点）
- **向量数据库**：PostgreSQL + pgvector
- **Embeddings**：OpenAI 兼容接口
- **前端**：React + Vite（v0.6+）

## 当前版本：v0.1

最小可跑版本 — FastAPI + LangChain + SSE 流式对话。

```
用户 → POST /api/chat → LangChain ChatOpenAI → SSE 流式返回
```

已实现：
- FastAPI 项目骨架 + CORS 中间件
- LangChain ChatOpenAI 封装（支持 OpenAI 兼容接口）
- SSE 流式对话接口
- Pydantic Settings 配置管理
- Health check 端点

## 快速开始

前置条件：[uv](https://docs.astral.sh/uv/)

### 首次运行

```bash
# 1. 克隆
git clone git@github.com:GinWU05/ai-workflow.git
cd ai-workflow

# 2. 声明 Python 版本
PYTHON_VERSION=3.14.4

# 3. 安装 Python 并创建虚拟环境
uv python install $PYTHON_VERSION
uv venv .venv --python $PYTHON_VERSION
source .venv/bin/activate

# 4. 安装依赖
uv pip install -r requirements.txt

# 5. 配置环境变量
cp .env.example .env
# 编辑 .env，填入你的 LLM_API_KEY

# 5. 启动
uvicorn app.main:app --host 0.0.0.0 --reload

# 6. 确认可用后固定 Python 版本
uv python pin $PYTHON_VERSION
```

### 每次启动

```bash
cd ai-workflow
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --reload

# 停止开发时
deactivate
```

### 重置项目

```bash
deactivate
rm -rf .venv app/__pycache__

# 删除 uv 管理的 Python 3.14（可选）
# uv python uninstall 3.14
```

### 验证

```bash
curl -N -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "你好"}'
```

健康检查：`curl http://localhost:8000/health`

## 环境变量

- `LLM_API_KEY` — LLM API 密钥（必填）
- `LLM_BASE_URL` — LLM API 地址，默认 `https://api.openai.com/v1`
- `LLM_MODEL` — 模型名称，默认 `gpt-4o-mini`

## 项目结构

```
ai-workflow/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # Pydantic Settings 配置
│   ├── api/
│   │   └── chat.py          # 对话接口 (SSE)
│   ├── core/
│   │   └── llm.py           # LLM 封装 (ChatOpenAI)
│   ├── models/
│   │   └── schemas.py       # Pydantic 请求/响应模型
├── docs/
│   ├── plan-v1.md           # v1 迭代计划（自写引擎 + 内存模拟）
│   └── plan-v2.md           # v2 迭代计划（LangChain + pgvector）
├── requirements.txt
├── .env.example
├── README.md
└── README.zh.md
```

## 迭代路线

- **v0.1** — 能聊天 ✅ （当前版本）
- **v0.2** — 有记忆的对话（ConversationBufferMemory + 会话管理）
- **v0.3** — RAG 知识库（文档切片 → Embedding → pgvector 检索）
- **v0.4** — LangGraph 工作流引擎（条件分支、追问节点）
- **v0.5** — Agent 模式（ReAct + Tool Calling）
- **v0.6** — React 前端工作台
- **v0.7** — Docker 部署 + 完整文档

详细计划见 `docs/plan-v2.md`。

## API 端点

- `POST /api/chat` — 流式对话（SSE）
- `GET /health` — 健康检查

## 设计原则

- 每个版本独立可跑，不依赖未完成功能
- LangChain 组件用官方推荐方式，方便讲清原理
- 配置外置（.env），不硬编码 API key
- 代码结构清晰，模块职责单一

## Out of Scope

- 用户认证
- 分布式数据库
- 水平扩展