# 安装、迁移与服务器更新

Python 3.12+ 可运行 Agent 新实验，沿用项目科学计算依赖；冻结 M0–M5 工件继续要求原精确版本。源码构建使用 Node/npm；更新 ZIP 带预构建 frontend/dist，不需要服务器现场构建前端。

## 本机启动

```powershell
python genescope.py setup
.\start_agent.cmd --no-browser
```

Linux/macOS：`sh start_agent.sh --no-browser`。默认 `http://127.0.0.1:8787`。已有 `.venv-local` 与前端成品时直接启动。双终端开发继续使用原 WEB_DEVELOPMENT.md。模型配置示例在 `config/agent.env.example`；后端自动读取项目根目录 `.env.agent.local`，显式环境变量优先。文件按纯 KEY=VALUE 读取，不执行命令，也不展开变量。该文件被 Git 和发布打包器排除。

```powershell
$env:GENESCOPE_AGENT_PROVIDER='openai'
$env:GENESCOPE_AGENT_BASE_URL='https://api.openai.com/v1'
$env:GENESCOPE_AGENT_MODEL='your-tool-capable-model'
$env:GENESCOPE_AGENT_API_KEY='在本机填入密钥'
.\start_agent.cmd
```

供应商须支持 `/chat/completions`、函数工具和 SSE `stream=true`。地址使用供应商指定的 API 基址；OpenAI 示例带 `/v1`，DeepSeek 官方地址可直接使用 `https://api.deepseek.com`。允许 HTTPS 和本机 HTTP。无密钥本机服务可留空密钥。不能连接时任务明确失败，不回退伪造模型回答。`GENESCOPE_AGENT_PROVIDER=adaptive` 显式启用无需模型的可复现策略；未配置模型时默认此模式。

## 数据库迁移

首次创建应用自动建立 `research_memory/research.sqlite3`，事务应用幂等 schema v1（参考 `backend/app/agent/migrations/001.sql`）。不修改原账户数据库。表为 sessions、messages、tasks、events 和 schema_migrations，WAL 模式。账户继续使用原迁移。

停服务后备份整个 `research_memory/`、`experiment_runs/`、`model_registry/`、`account_data/`、`datasets/` 和部署环境。不要在仍有活动写入时只复制 SQLite 主文件而漏掉 WAL。恢复代码不会自动启动中断的科研任务，用户检查后恢复。

## 更新 ZIP

从[v3.0.0 Release](https://github.com/wujiangbin0604-cmyk/bioproject/releases/tag/v3.0.0)下载`GeneScope3_Agent_v3.0.0.zip`及其`.zip.sha256`。更新包包含完整源码、前端成品和公开科研证据，清单`genescope3_manifest.json`逐文件记录SHA-256，旁边校验文件对应ZIP本身。源码提交后执行`python scripts/build_agent_release.py`可重新构建，使用`--output`指定新的输出路径。构建器使用git跟踪文件和明确新增白名单，排除原矩阵、动态模型/实验、账户数据、密钥、其他未跟踪个人研究资料和旧ZIP。

部署步骤：

1. 停止 GeneScope 单 worker 服务，备份上述持久目录和现有代码。
2. 核对 ZIP SHA-256，再解压到新的代码目录；运行 `python scripts/verify_agent_release.py <解压目录>` 核对每个文件。
3. 将既有持久数据接入新目录，保留用户环境/网关配置。首次启动会创建 Agent 数据库，原账户不迁移到新库。
4. 用已有服务方式启动 FastAPI，生产仍为单 worker；本机可用 start_agent。新依赖不超出原运行依赖。
5. 检查 `/api/v1/agent/capabilities`、数据集状态、原账户、一次新实验、SSE 与报告下载。失败时停服务，恢复旧代码和停机备份。

公网部署继续采用既有 HTTPS/认证网关与本机写限制。Agent 任务是单机科研工作区，尚无账户级多租户权限；不可只设置开放来源就对公网暴露写接口。更新包未自动上传或部署服务器。

## 验收命令

```powershell
.venv-local\Scripts\python -m pytest backend/tests/test_agent.py backend/tests/test_platform2.py -q --basetemp=D:\gs-tests
cd frontend
npm run build
npm test
```

启动验收服务（例如端口 8793）并导入官方 GSE45827 后：

```powershell
.venv-local\Scripts\python scripts/agent_live_acceptance.py --project acceptance-new
.venv-local\Scripts\python scripts/agent_browser_acceptance.py
```

浏览器脚本使用已安装 Chrome 与 Playwright ffmpeg；没有这些组件时按 Playwright 提示安装。真实场景会实际消耗计算和生成新任务；测试用 iris 数据只位于隔离临时目录，不能当作 GEO 结果。

## DeepSeek 配置

本机 `.env.agent.local` 可设置 `GENESCOPE_AGENT_PROVIDER=openai`、`GENESCOPE_AGENT_BASE_URL=https://api.deepseek.com`、`GENESCOPE_AGENT_MODEL=deepseek-flash`、`GENESCOPE_AGENT_THINKING=disabled` 和私有密钥。`deepseek-v4-pro` 可通过模型名切换。当前接入使用 Chat Completions 协议。参考 [官方接口](https://api-docs.deepseek.com/) 与 [工具调用说明](https://api-docs.deepseek.com/guides/tool_calls/)。
