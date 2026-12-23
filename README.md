# 校园课程智能助手

基于 **FastAPI + Vue 3 + LangChain/LangGraph + MCP + Chroma** 的校园课程 Agent 项目。

学生可以用自然语言查询个人课表、检索课程资料、生成学习计划并在确认后保存；管理员可以维护用户、课程、课表以及知识库文档（上传、预览、查看向量分片、重新入库、删除）。

## 功能概览

| 角色 | 功能 |
| --- | --- |
| 学生 | 登录/注册、个人信息、修改密码、我的课表（只读本人）、学习计划（手动新增/删除）、课程助手（查课表、问资料、生成并保存计划） |
| 管理员 | 用户管理、课程管理、课表管理、文档管理（批量上传 `.txt/.md/.pdf/.docx`、预览、查看向量分片、重新入库、删除）、课程助手 |
| 通用 | JWT 鉴权、统一返回结构、全局异常处理、文件上传、静态资源挂载 |

## 技术栈

- **前端**：Vue 3 + Vite + Element Plus + Axios + Vue Router + marked + DOMPurify
- **后端**：FastAPI + SQLAlchemy 2 + PyMySQL + PyJWT + bcrypt + Pydantic Settings
- **Agent**：LangChain / LangGraph + langchain-mcp-adapters + DeepSeek（OpenAI 兼容接口）
- **MCP**：FastMCP，Streamable HTTP，默认 `http://127.0.0.1:8001/mcp`
- **RAG**：Chroma（默认 `127.0.0.1:8002`）+ SiliconFlow `BAAI/bge-m3` 向量模型
- **数据库**：MySQL 8.0+
- **文件解析**：`pypdf`、`python-docx`

## 系统架构

```text
浏览器（Vue 3，:5173）
   │  HTTP / SSE
   ▼
FastAPI 后端（:8000）
   ├── /api/chat/stream → LangGraph Agent → LLM（DeepSeek）
   │        │ 每轮携带 Authorization + X-Chat-Turn-Id 调用 MCP
   │        ▼
   │   MCP 服务（FastMCP，:8001/mcp）
   │     ├─ get_my_schedules   → MySQL（查询当前登录用户课表）
   │     ├─ search_course_docs → Chroma（:8002，向量检索课程资料）
   │     └─ save_study_plan    → MySQL（保存学习计划，按轮次去重）
   ├── /api/documents/* → 知识库文件（backend/data/kb）+ Chroma
   └── 其他业务接口 → MySQL
```

MCP 工具通过请求头中的 JWT 识别当前用户，模型不能自行填写用户 ID；学习计划保存时会校验后端生成的 `X-Chat-Turn-Id`，防止同一轮对话重复保存。

## 目录结构

```text
campus-course-agent/
├── backend/
│   ├── app/
│   │   ├── api/            # 路由：auth、user、files、course、schedule、study_plan、document、chat、mcp
│   │   ├── services/       # 业务逻辑：auth、user、course、schedule、study_plan、document、rag、agent、mcp_client
│   │   ├── models/         # ORM：用户、课程、课表、学习计划、知识库文档
│   │   ├── schemas/        # Pydantic 请求/响应模型
│   │   ├── common/         # 统一返回、异常处理
│   │   ├── dependencies/   # JWT 鉴权（当前用户 / 管理员 / MCP）
│   │   ├── utils/          # JWT、密码哈希
│   │   ├── config.py       # 配置与文件目录常量
│   │   ├── database.py     # SQLAlchemy 引擎与会话
│   │   └── main.py         # FastAPI 入口
│   ├── mcp_server.py       # MCP 服务入口
│   ├── data/kb/            # 知识库原文件（运行时生成）
│   ├── data/chroma/        # Chroma 持久化目录（运行时生成）
│   ├── uploads/            # 头像等上传文件（运行时生成）
│   ├── requirements.txt
│   ├── .env.example
│   └── .env                # 本地配置（勿提交真实密钥）
├── frontend/
│   ├── src/
│   │   ├── api/            # 接口封装
│   │   ├── views/          # 页面
│   │   ├── layouts/        # 布局与菜单
│   │   ├── router/         # 路由与登录守卫
│   │   ├── utils/          # 请求封装、登录态
│   │   └── assets/
│   ├── vite.config.js
│   └── .env.development
├── sql/
│   └── backend.sql         # users 表结构 + 演示账号
├── .gitignore
└── README.md
```

## 环境要求

- Node.js：`^22.18.0 || >=24.12.0`（见 `frontend/package.json` 的 `engines`）
- Python 3.12+（开发环境为 3.13）
- MySQL 8.0+
- Chroma 服务（`chromadb` 已包含在 `requirements.txt` 中，本地启动即可）
- 一个 OpenAI 兼容的对话模型密钥（默认 DeepSeek）
- 一个 OpenAI 兼容的 Embedding 密钥（默认 SiliconFlow）

## 配置

在 `backend/.env` 中配置（可从 `.env.example` 复制）：

```env
# 数据库
DATABASE_URL=mysql+pymysql://root:password@127.0.0.1:3306/backend
JWT_SECRET_KEY=change-me-to-a-long-random-string
JWT_EXPIRE_HOURS=24
JWT_ALGORITHM=HS256

# 后端调用 MCP
MCP_HOST=127.0.0.1
MCP_PORT=8001
MCP_PATH=/mcp

# 对话模型
LLM_BASE_URL=https://api.deepseek.com
LLM_API_KEY=替换为你的对话模型密钥
LLM_MODEL_NAME=deepseek-flash
AGENT_RECURSION_LIMIT=14

# 向量模型与 Chroma
EMBEDDING_API_KEY=替换为你的向量模型密钥
EMBEDDING_BASE_URL=https://api.siliconflow.cn/v1
EMBEDDING_MODEL=BAAI/bge-m3
CHROMA_HOST=127.0.0.1
CHROMA_PORT=8002
CHROMA_COLLECTION=course_docs
```

说明：

- `LLM_API_KEY`、`EMBEDDING_API_KEY` 缺失时，相关功能会在调用阶段报错并提示配置问题
- `EMBEDDING_MODEL` 必须与已入库向量使用的模型一致；更换模型后需要重新入库
- 向量集合为全站共享，资料管理仅管理员可用

## 启动步骤（PowerShell）

按顺序启动：**MySQL → 后端依赖安装 → Chroma → MCP → FastAPI 后端 → 前端**。

### 1. 准备数据库

先创建空库（库名需与 `.env` 中 `DATABASE_URL` 一致）：

```sql
CREATE DATABASE backend DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

导入 `sql/backend.sql`（建立 `users` 表并写入演示账号）：

```powershell
mysql -u root -p backend < sql/backend.sql
```

说明：

- 其他业务表（`courses`、`schedules`、`study_plans`、`kb_documents`）由后端启动时的 `Base.metadata.create_all` 自动创建
- `sql/backend.sql` 含 `DROP TABLE IF EXISTS users`，重复执行会清空用户表，请勿在有正式数据的库上误跑
- `create_all` 只建新表，不会修改已有表结构；表结构变更需手工执行 `ALTER TABLE` 或使用迁移工具

### 2. 安装后端依赖

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. 启动 Chroma

新开一个终端，保持运行：

```powershell
cd backend
.\.venv\Scripts\chroma.exe run --path data\chroma --host 127.0.0.1 --port 8002
```

向量数据持久化在 `backend/data/chroma`。

### 4. 启动 MCP 服务

新开一个终端，保持运行：

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python mcp_server.py
```

注意：

- FastMCP **不会热重载**。修改 `mcp_server.py` 或工具依赖的服务代码后，必须重启本进程，否则后端可能加载到旧工具列表
- 当前提供 3 个工具：`get_my_schedules`、`search_course_docs`、`save_study_plan`

### 5. 启动 FastAPI 后端

新开一个终端：

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- 健康检查：<http://127.0.0.1:8000/>
- 接口文档：<http://127.0.0.1:8000/docs>

### 6. 启动前端

新开一个终端：

```powershell
cd frontend
npm install
npm run dev
```

访问 <http://127.0.0.1:5173>。

`frontend/.env.development` 默认：

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

即前端直接请求后端地址；如需走 Vite 代理（`vite.config.js` 已将 `/api`、`/uploads` 代理到 `127.0.0.1:8000`），可将 `VITE_API_BASE_URL` 留空。

## 内置演示账号

导入 `sql/backend.sql` 后可用：

| 用户名 | 密码 | 角色 | 用途 |
| --- | --- | --- | --- |
| `admin` | `admin` | 管理员 | 可见用户管理、课程管理、课表管理、文档管理 |
| `aaa` | `123` | 学生 | 我的课表、学习计划、课程助手 |
| `bbb` | `123` | 学生 | 同上，可用于验证数据隔离 |

页面自行注册的用户角色固定为 `student`，不会自动成为管理员。

## 核心流程

### 课程助手（Agent + MCP）

1. 前端通过 `POST /api/chat/stream` 发送问题与最近历史（最多保留 12 条消息，即 6 轮）
2. 后端每轮从 MCP 服务加载工具，并在请求头中透传 `Authorization` 与 `X-Chat-Turn-Id`
3. LangGraph Agent 按需调用工具：
   - `get_my_schedules`：按单日或日期区间查询当前用户课表
   - `search_course_docs`：检索共享课程资料，返回相关片段及来源
   - `save_study_plan`：仅在用户明确要求“保存/记录”时写入学习计划；同一轮重复调用会被拒绝
4. 流式事件包括 `status`、`token`、`tool_start`、`tool_end`、`done`、`error`；仅成功完成的问答会进入前端历史

对话模型在 `backend/app/config.py` 中默认 `LLM_MODEL_NAME=deepseek-flash`，可通过 `.env` 覆盖。

### 文档入库与 RAG

管理员在「文档管理」页面上传 `.txt/.md/.pdf/.docx`（单文件不超过 100 MiB），流程如下：

1. 校验扩展名、大小，保存原文件到 `backend/data/kb/`（`disk_name` 使用 UUID，避免重名）
2. 在 `kb_documents` 表创建记录（初始 `ingested=false`）
3. 抽取纯文本：`.txt/.md` 直接读取，`.pdf` 用 pypdf，`.docx` 用 python-docx
4. 切分片段（约 500 字符、重叠 50 字符），生成元数据 `source`、`scope`、`doc_id`
5. 片段 ID 形如 `doc-{doc_id}-chunk-{index}`，调用 Embedding 模型生成向量后写入 Chroma 集合 `course_docs`
6. 全部成功后更新 `ingested=true`；任一步失败会清理已写入的分片，并回滚该批上传

检索时 `search_course_docs` 将问题向量化，在 Chroma 中取最相似的 3 个片段返回 `text` 与 `source`。

页面上的「查看分片」可直接看到某份资料在 Chroma 中的全部分片（ID、序号、文本、元数据），无需再在 PowerShell 中手动查询 Chroma。

## API 概览

所有业务接口以 `/api` 为前缀，统一返回 `{ "code": 200, "message": "...", "data": ... }`。

| 模块 | 接口 |
| --- | --- |
| 认证 | `POST /api/auth/register`、`POST /api/auth/login`、`POST /api/auth/token`（Swagger OAuth2） |
| 用户 | `GET/PUT /api/user/me`、`PUT /api/user/password`、`GET /api/user/list`、`POST /api/user`、`PUT/DELETE /api/user/{id}` |
| 文件 | `POST /api/files/upload` |
| 课程（管理员） | `GET/POST /api/courses`、`PUT/DELETE /api/courses/{id}` |
| 课表 | `GET /api/schedules`（学生仅本人，管理员可按 `user_id` 筛选）、`POST/PUT/DELETE`（管理员） |
| 学习计划 | `GET/POST /api/study-plans`、`DELETE /api/study-plans/{id}` |
| 课程助手 | `POST /api/chat/ask`、`POST /api/chat/stream`（SSE） |
| 文档（管理员） | `GET/POST /api/documents`、`DELETE /api/documents/{id}`、`GET /api/documents/{id}/preview`、`POST /api/documents/{id}/reingest`、`GET /api/documents/{id}/chunks` |
| MCP 调试 | `GET /api/mcp/my-shedules`（保留原路径拼写） |

## 冒烟检查

1. 用 `admin` / `admin` 登录，侧栏出现用户管理、课程管理、课表管理、文档管理
2. 用 `aaa` / `123` 登录，侧栏出现我的课表、学习计划，看不到管理菜单
3. 在「文档管理」上传一份资料，确认列表显示“已入库”，并能预览、查看分片
4. 在「课程助手」提问“我明天有什么课？”与“根据课程资料，××是什么？”，观察过程区的工具调用
5. 让助手制定学习计划，先说“保存”后确认「学习计划」页面出现记录；同一轮再次保存应被拒绝
6. 修改个人信息、上传头像，修改密码后重新登录（演示后可改回）

## 常见问题

| 现象 | 排查 |
| --- | --- |
| AI 不调用检索工具或提示工具不存在 | MCP 服务未启动或仍是旧进程；修改 `mcp_server.py` 后必须重启，确认当前工具包含 `get_my_schedules`、`search_course_docs`、`save_study_plan` |
| 检索返回错误 / 回答“资料检索当前不可用” | 检查 Chroma（`:8002`）、`EMBEDDING_API_KEY`、`EMBEDDING_MODEL` 及后端日志；`error` 不等于“没有检索到资料” |
| 入库成功但页面状态没有更新 | 刷新列表；`ingested` 以数据库中记录为准，必要时点击「重新入库」 |
| 后端启动报数据库连接错误 | 确认 MySQL 已启动、库已创建、`.env` 中 `DATABASE_URL` 账号密码正确 |
| `Unknown column 'study_plans.turn_id'` | 已有库不会自动加列，手工执行：`ALTER TABLE study_plans ADD COLUMN turn_id VARCHAR(32) NULL, ADD UNIQUE KEY uq_study_plan_user_turn (user_id, turn_id);` |
| 前端提示登录失效 / 接口 401 | 确认后端已启动；清除浏览器过期 token 后重新登录 |
| 注册后没有「用户管理」 | 正常：新用户是 `student`；请用 `admin` 登录 |
| 导入 SQL 后登录失败 | 确认连接的是导入过 `backend.sql` 的库；演示账号密码见上表 |
| 上传头像失败 | 确认 `backend/uploads` 可写；文件后缀在允许列表内且不超过 100 MiB |
| AI 回答“未配置 LLM_API_KEY” | 在 `backend/.env` 中填写有效的对话模型密钥并重启后端 |

## 开发注意事项

- 不要提交包含真实密钥的 `.env`；`.env.example` 仅保留占位配置
- 修改 `mcp_server.py` 后重启 MCP；修改后端业务代码依赖 `uvicorn --reload` 或手动重启（重启后已建立的对话流会断开）
- 运行时数据目录（`backend/data/`、`backend/uploads/`）已被忽略；`sql/backend.sql` 的演示账号头像路径指向 `uploads` 下的示例文件，缺失不影响登录
- 当前仓库暂无自动化测试，改动后请按上面「冒烟检查」走一遍核心流程

## 后续可改进

- 补充后端/前端自动化测试与 CI
- 引入 Alembic 管理数据库表结构变更，补全所有表的初始化 SQL
- RAG 增加相似度阈值、重排与可配置 Top-K，并支持更多文档格式
- 清理仓库中历史提交的 `node_modules`、`__pycache__` 等构建产物
- 修正 MCP 调试接口 `/api/mcp/my-shedules` 的路径拼写

