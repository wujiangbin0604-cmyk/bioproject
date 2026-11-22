# 账户系统部署与回滚（2026-11-22）

本文件记录本地已验收的后端代码＋前端增量包。**2.1.0已同步实现源码；本次不发布服务器ZIP、不执行服务器更新。** ZIP由作者私有交付，不提供指向仓库中不存在文件的下载链接。应先取得下列真实同名包和SHA文件，再使用操作步骤；它不同于仓库现有的20261109前端包。

| 工件 | 已验证值 |
|---|---|
| 服务器更新包 | `GeneScope2_Accounts_20261122_v5.zip` |
| 大小 | 3,968,958字节 |
| SHA-256 | `41fb960498aff8366ee8e7c694e2d19e561375e185bb253ab528aa12641f16e6` |
| 源码归档（私有交付） | `GeneScope2_Accounts_Source_20261122_v5.zip` |
| 源码归档SHA-256 | `1d9bc89960eba1ee58a1168490ce47db740698d6bf8c94b683c06a422f724e5f` |

[功能与边界](ACCOUNTS_AND_LEADERBOARD.md) · [API](ACCOUNTS_API.md) · [验收记录](ACCOUNTS_VALIDATION_20261122.md)

## 更新步骤

本次是后端代码+前端增量更新，不能使用旧frontend-only更新工具。不会重打/替换表达数据、模型、旧研究结果或持久化实验，不改变现有HTTPS网关/TLS/访问认证。新账户仅用于平台身份与游戏成绩，原分析模块访问范围保持原样。

主包`GeneScope2_Accounts_20261122_v5.zip`含运行代码、迁移、前端成品、原文件摘要校验器及部署/回滚工具，不含数据库、真实用户、会话、TLS测试密钥、密码、原始数据或模型。现有发布必须为带完整schema2清单的GeneScope2，否则工具停止，不能绕过或重写旧哈希。

## 执行

先通过现有Workbench/SFTP上传ZIP和.zip.sha256到/root。运行以下命令只提取经过校验的包，再执行其中部署脚本：

```bash
cd /root
sha256sum -c GeneScope2_Accounts_20261122_v5.zip.sha256 && \
stage=$(mktemp -d /root/genescope-accounts-launch-XXXXXX) && \
python3 -m zipfile -e /root/GeneScope2_Accounts_20261122_v5.zip "$stage" && \
bash "$stage/deploy_accounts.sh"
```

脚本再次校验ZIP并提取到独立/root/genescope-accounts-XXXXXX。读取唯一genescope2/web容器的真实Compose标签、发布目录、配置文件、端口和挂载，打印所有容器以供核对现有网关。不沿用旧目录猜测；实际项目名不是genescope2或不存在数据集挂载时停止，先核实环境。

它依次检查任务已结束、验证原发布每个文件摘要、对新包dry-run、保存旧镜像标签、备份修改的代码/前端/发布清单及全部原Compose配置文件（config-backups内逐文件SHA）、应用经过白名单的代码、只构建web。新增overlay放在staging中，不改原Compose文件。迁移前只停止web，其他网关服务不停止；为实际datasets挂载父目录下accounts创建0700/UID10001的独立持久化目录。镜像内以UID10001运行manage，先SQLite在线备份既有库（含WAL中的已提交内容），再执行增量迁移；随后仅启动web。初次部署没有旧账户库时建立新库。遇到失败立即停止，按本文回滚章节恢复，不要反复重复更新。

旧镜像与旧配置均保留；数据库路径为新overlay中的宿主accounts/accounts.sqlite3，服务内/app/account_data/accounts.sqlite3。备份位于同目录backups/pre-migration-时间.sqlite3。账户目录必须在发布目录之外、持久化磁盘上；不要在NFS或临时文件系统上运行SQLite。不要把账户库、WAL、SHM或备份放进静态/public目录。

## 上线验收

脚本会等待API/冻结模型就绪（不会在up -d后立即判定失败），检查me的HttpOnly/Secure/SameSite Cookie、真实榜单接口和研究JSON。再通过原HTTPS网址及原访问认证方式访问：

1. 两个独立浏览器/隐身窗口分别注册不同用户，检查Cookie属性和刷新登录状态。
2. 分别完成5关正式挑战；正确关联用户名、结算积分、个人历史及全站/周榜。试玩不入榜。
3. 验证我的历史不会显示另一用户，匿名榜单不显示邮箱。保留#gh-leaderboard锚点。
4. 在没有运行实验时执行当前带新增overlay的`docker compose ... restart web`，再次登录/查看成绩确认持久化。以docker inspect标签中的全部实际配置文件为准，不漏掉原网关覆盖或新账户overlay。
5. 检查研究页、数据集、旧模型预测、实验配置与历史、Gene Hunter试玩。HTTPS应无混合内容，POST同源/api；不为得到200而关闭认证或Secure Cookie。

目前没有远程登录或线上执行证据，只有本地HTTPS端到端验收。服务器Docker构建、持久化路径/权限和现有网关实际状态必须以部署时输出为准。

## 限制与运营

当前单web/单本地SQLite适合现有部署，不支持把同一个库跨多服务器共享；扩容时需设计PostgreSQL迁移。邮箱不验证所有权且暂无邮件找回，不自动创建管理员或初始密码。账户与游戏表私有，旧实验是原共享工作区。限流的IP桶可能共享代理地址；不擅自信任转发头。账户日志仅记错误类型/公开错误码，不打印密码、Cookie或CSRF。

防作弊可阻止任意前端score与时间修改、非法题目、顺序、超时、越权和重复结算；不能保证识别合法操作的机器人。上线后应备份账户目录并监控磁盘/错误率，避免清理镜像时误删保存的回滚标签。


## 回滚

使用部署成功或失败时打印的真实`/root/genescope-accounts-XXXXXX`目录，其中有context.json及apply-result.json。不要把启动器的genescope-accounts-launch目录当作实际更新记录。保留目录中的update_accounts.py、update_frontend.py、rollback_accounts.sh及Compose覆盖文件。

```bash
# 把下面路径替换为部署时实际输出的目录（这是唯一需按现场填写的值）
bash /root/genescope-accounts-XXXXXX/rollback_accounts.sh /root/genescope-accounts-XXXXXX
```

脚本先停止web，校验当前发布和备份摘要，恢复原代码、前端、清单，以原完整Compose配置和保存的旧镜像ID启动web，不依赖网络重建。原网关、TLS、认证、数据集、模型和历史实验不变。账户数据库和迁移前备份全部保留，不自动恢复旧DB，因为那会抹去备份后新增用户/成绩。

旧版本没有账户功能时，回滚后账户入口消失是预期行为；数据库仍保留，修复再升级后可恢复访问。若确有数据库损坏，须先停止所有写入、额外保存当前DB/WAL/SHM，并由管理员根据备份时间确认数据损失范围，再在离线维护中恢复；不要直接覆盖正在使用的SQLite文件。本版迁移只新增表，不执行DROP或降级删除。

回滚后按本文上线验收章节等待/api/v1/health并检查原网站HTTPS、模型、数据和游戏试玩。若部署在构建阶段失败、尚未停旧容器，可保持旧容器服务，仍应恢复磁盘代码，避免下次重建混入未验收代码。
