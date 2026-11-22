# 2.1.0 源码下载与本地运行验收

日期：2026-11-22。2.1.0补齐了之前仅发布文档的账户实现、必要路由、依赖、数据库迁移、样式及允许公开的研究资源。旧Release 2.0.1不会因main更新而自动替换；需要新账户功能请下载[当前main源码ZIP](https://github.com/wujiangbin0604-cmyk/bioproject/archive/refs/heads/main.zip)。

## 使用步骤

准备Python **3.14.0**、Node.js **24**及首次安装所需网络。完整解压源码到可写目录，进入包含genescope.py的文件夹：

```bash
python genescope.py setup
python genescope.py
```

Windows也可双击`start_local.cmd`自动完成首次准备。打开`http://127.0.0.1:8787`。后续运行不需要Node或云服务器；端口占用可用`python genescope.py --port 8788`。旧源码升级时运行`python genescope.py setup --rebuild-frontend`。

本机HTTP账户配置由本地应用实例自动设置，严格限制相同回环主机、协议和端口；生产API工厂默认仍使用Secure Cookie。账户与正式游戏成绩在`account_data/accounts.sqlite3`持久保存，与线上账户独立。不要删除或上传这个目录。

## 干净副本实测

从待提交Git内容导出源码，确认副本中没有`.git`、`.venv-local`、node_modules、frontend/dist、account_data、私有研究目录或原始数据。然后使用全新虚拟环境和独立npm安装执行真实setup；没有复制主工作区的环境或前端成品。可以利用正常软件包下载缓存，这不等于复用项目环境。

| 检查 | 实际结果 |
|---|---|
| `python genescope.py setup` | 新虚拟环境依赖安装、npm ci及生产构建成功 |
| 补丁后的`npm ci`、`npm test`、`npm run typecheck`、`npm run build` | 成功；26个前端测试通过 |
| 干净副本`pytest backend/tests deployment/tests` | **201通过、0失败、4跳过**，52.56秒 |
| 普通HTTP实际启动器 | 使用副本自己的虚拟环境启动，API和冻结M1可用 |
| 两个独立Cookie用户 | 注册、各完成五关，真实成绩30800/22800，榜单与历史隔离正确 |
| 直接改score、重复结算、越权 | 被拒绝 |
| 真实浏览器界面 | HTTP注册、正式五关游戏、结算、个人中心、刷新通过 |
| 实际关闭并重启启动器及uvicorn子进程 | Cookie会话、用户和成绩保留 |
| 数据集与研究 | 空数据集明确pending；第二轮公开JSON、匿名正文和18图可读 |
| 冻结M1推理 | 合成格式示例成功；只作功能检查，不是性能证据 |

4个跳过项分别是：未安装测试专用`@balena/dockerignore`、没有Docker引擎、没有私有本机GEO矩阵、没有私有真实开发样本。它们不属于正常安装依赖；没有把这些跳过项目写成通过。新账户本地配置与生产Cookie隔离另有23项针对性测试通过。

实际安装的是锁定运行依赖。测试依赖仅在上述隔离副本中额外安装，不是普通用户启动要求。原始安装/构建日志、JUnit、浏览器截图和测试数据库保留在本地，公开仓库只保留汇总。

## 依赖审计范围

修复了`follow-redirects`的兼容补丁，锁定文件从1.16.1更新到1.16.3；相关高危告警涉及1.16.0–1.16.1，修复版从1.16.2开始，见[维护者安全公告](https://github.com/advisories/GHSA-mrwp-f3q8-3g9p)。

安装后仍有3个中危npm条目，涉及ECharts、React Router及其DOM包装。审计给出的修复需要跨主版本升级，未运行`npm audit fix --force`或未经评估替换现有技术栈。当前应用是客户端SPA，图表默认richText提示，但这些使用方式不能当作依赖告警已消除。详情见[ECharts公告](https://github.com/advisories/GHSA-fgmj-fm8m-jvvx)、[Router重定向公告](https://github.com/advisories/GHSA-wrjc-x8rr-h8h6)。本验收证明指定环境下可运行，不宣称零漏洞或适合直接公开生产部署。

## 数据与部署边界

源码包含原可信冻结模型和合成格式输入，未新增原始表达矩阵、他人实验/账户、私有研究模型、测试TLS密钥或完整私人论文。数据集分析和新训练需要用户导入合法数据；研究静态页与缺少私有工件时的动态研究空态分开处理。

正常本地启动不需要服务器更新工具。开发者如需另建服务器增量包，在构建前端后显式提供唯一包名和兼容旧发布目录：

```bash
python -m cloud_deployment.build_accounts_update --name YOUR_UNIQUE_NAME --release PATH_TO_EXISTING_RELEASE
```

该命令的旧发布目录只用于dry-run，不从公共源码伪造数据或模型。源码推送不会修改已有线上服务器、旧发布ZIP或私人论文。
