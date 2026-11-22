# 账户与基因猎手 API（2026-11-22 实现记录）

**2.1.0已同步这些接口的实现源码。** 从main下载安装后，本机工作台自动采用仅回环同源的HTTP Cookie配置；生产后端仍默认Secure Cookie与显式来源白名单。本地账户数据不与线上同步，本次没有执行服务器更新。

沿用FastAPI，新增用户范围的同源`/api`接口；既有`/api/v1`科研接口保持。成功响应`{"status":"available","data":{...}}`；失败`{"status":"error","error":{"code":"...","message":"..."}}`。OpenAPI `/docs`同时包含请求字段。账户响应均`Cache-Control: no-store`。

## 会话与CSRF

生产必须HTTPS。先GET `/api/auth/me`获取匿名会话与`data.csrf_token`，保存服务端设置的`__Host-genescope_session` Cookie。Cookie为HttpOnly、Secure、SameSite=Lax、Path=/、无Domain；数据库只保存随机会话值的SHA-256摘要，有效期7天，注册/登录/退出均旋转并撤销旧会话。前端不在localStorage保存密码或认证令牌；CSRF仅在内存中，正式游戏局ID可存sessionStorage用于刷新恢复。

所有POST须带JSON、合法`Origin: https://47.243.232.201`、`X-CSRF-Token`及Cookie。token绑定当前会话；登录后重新读取me，不复用旧token。CSRF方案参考[OWASP同步器令牌与来源检查](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)。密码使用[Argon2id](https://argon2-cffi.readthedocs.io/en/stable/parameters.html)，64MiB、3次迭代、2条并行通道、每密码随机盐；哈希并发限2，避免小型服务器耗尽内存。

```javascript
const base = ''; // 从同源网站开发者控制台运行；不需要把Cookie读入JS
const me = await fetch(base+'/api/auth/me', {credentials:'same-origin'}).then(r=>r.json());
const response = await fetch(base+'/api/auth/register', {
  method:'POST', credentials:'same-origin',
  headers:{'Content-Type':'application/json','X-CSRF-Token':me.data.csrf_token},
  body:JSON.stringify({username:'你的昵称',email:'your-email@example.com',
    password:'请使用你自己的至少12位密码123',confirm_password:'请使用你自己的至少12位密码123'})
});
console.log(response.status); // 不打印密码、Cookie或token
```

## 接口

| 方法与路径 | 请求 | 返回 |
|---|---|---|
| POST /api/auth/register | username,email,password,confirm_password | 201，user与新CSRF；自动登录 |
| POST /api/auth/login | email,password | user与新CSRF |
| POST /api/auth/logout | `{}` | 撤销会话并返回匿名状态 |
| GET /api/auth/me | 无 | user或null、csrf_token |
| POST /api/games/gene-hunter/start | `{}`，需登录 | 唯一session_id、sequence=0、state、5个levels、server_now、expires_at |
| GET /api/games/gene-hunter/session/{id} | 需所有者登录 | 恢复当前状态；已结算时含settlement，支持响应丢失后的恢复 |
| POST /api/games/gene-hunter/action | session_id,sequence,level_id,action，select时加gene_id | 服务器权威状态与下一sequence |
| POST /api/games/gene-hunter/finish | **仅session_id** | 正式成绩、历史最佳、有效次数、当前排名 |
| GET /api/games/gene-hunter/leaderboard | scope=all或week,page,page_size | 公开分页榜、当前用户排名、后端时间窗口 |
| GET /api/games/gene-hunter/my-stats | 登录 | best_score,valid_games,average_accuracy,all_time_rank,weekly_rank,achievements |
| GET /api/users/me/game-history | 登录，page,page_size | 本用户有效游戏历史 |

用户名NFKC规范化、3–24个字母/汉字/数字/下划线，规范化后casefold唯一。邮箱去空格、NFKC、casefold及域名IDNA处理，统一唯一；支持常见ASCII邮箱本地部分。密码12–128个字符，至少包含字母与数字；确认密码由服务端比较。不提供邮箱验证或找回邮件，不声称确认邮箱所有权。

`action`仅允许`start/select/finish/next`，sequence必须等于当前服务端版本，level_id必须为当前关。每行只允许选择一次，所有时间使用服务器收到请求的时间。各关可先观察后start，分别60/55/50/45/40秒；finish揭晓，next进入下一关或complete。游戏整体30分钟过期；同用户新开局会废弃未完成旧局。finish仅在五关complete后成功一次，提交score、客户端duration或事件替代值会因额外字段被拒绝。

高价值>=.8得800分，连续2/3/4+次倍率1.2/1.5/2；中等>=.5得300且断连，低值得0且断连。每关连击重置。正确率为高价值选择数/全部选择数，空选择为0。排名用时为各关服务器实际答题时长之和（超时最多按该关时限），不含关间观察。旧试玩规则不变，localStorage进度不导入任何账户。

每个用户每榜只取最高有效分；同分按答题耗时升序、完成时刻升序、成绩ID升序确定唯一顺序。本周按Asia/Shanghai周一00:00至下周一00:00半开区间，由后端计算。公开行只有用户ID、昵称、头像标识、分数/准确率/用时/连击/命中和完成时刻，没有邮箱、会话ID或密码哈希。

## 错误与限流

- 401 authentication_required / invalid_credentials：未登录、会话过期或登录凭据不正确。
- 403 origin_rejected / csrf_failed：来源或CSRF校验失败。
- 404 session_not_found：伪造/不属于当前用户的局，避免暴露另一用户存在性。
- 409 account_exists / sequence_conflict / invalid_action / round_expired / session_expired / session_closed / incomplete_game / verification_failed。
- 413 body_too_large；415 json_required；422 request_validation_failed / invalid_selection / invalid_email / invalid_username / weak_password / password_mismatch。
- 429 rate_limited / hash_capacity。

数据库固定窗口限流：注册30/IP/15分钟，登录8/邮箱/15分钟及120/IP/15分钟；开始20/用户/小时、动作180/用户/分钟、结算30/用户/分钟。限制重启后仍在库中。当前Nginx清除转发IP，故IP桶可能是代理共享地址，设计为较宽的辅助防线；不要直接信任公网传入的X-Forwarded-For。未配置外部可信代理IP传递时不声称逐访客IP精确限流。

## 数据与能力边界

SQLite WAL单实例、每次变更BEGIN IMMEDIATE、外键与唯一session_id成绩，迁移版本及SQL摘要校验。game_events记录服务端操作与时间；finish重放后比较完整state，事务写成绩并关闭局。直接改客户端分数、计时器或答案对象不会改变服务端成绩。

防作弊不等于证明真人：自动程序仍可能从可见热图推断答案、快速发送合法动作。本版不提供反机器人识别、设备证明或竞赛级公平保证。网络延迟计入答题用时。新增账户仅隔离账户和游戏数据；原科研模块仍是现有共享工作区，没有把旧实验静默归属于某位用户或宣称全平台数据多租户隔离。

## 本机HTTP与生产HTTPS

`python genescope.py`只监听127.0.0.1，`local_runtime.app`按应用实例设置本地Cookie，并严格限制来源为相同回环主机、协议和端口；不需要用户手动关闭全局Secure配置。原生产`backend.app.main`工厂默认保持Secure Cookie，本地配置不改变其他应用实例或全局环境。生产仍使用`__Host-genescope_session`；普通本地HTTP使用`genescope_session`，两者都为HttpOnly/SameSite。
