# 账户源码构建更新包

当前包名为`{{RELEASE_NAME}}.zip`。此包是必要后端代码及前端成品的增量包，没有数据库、密钥、模型或表达数据。与同目录生成的SHA文件一起交付；自建包的SHA应以本次实际生成文件为准，不能使用历史v5包的SHA。

此说明不属于本机启动步骤。只需在本地运行时，使用`python genescope.py setup`和`python genescope.py`即可。

服务器更新前取得已验证的现有GeneScope2发布目录，确认原网关/Compose/状态目录和在途实验。上传本ZIP及SHA到/root，校验后提取到独立目录，再执行包中的deploy_accounts.sh：

```bash
cd /root
sha256sum -c {{RELEASE_NAME}}.zip.sha256 && \
stage=$(mktemp -d /root/genescope-accounts-launch-XXXXXX) && \
python3 -m zipfile -e /root/{{RELEASE_NAME}}.zip "$stage" && \
bash "$stage/deploy_accounts.sh"
```

脚本读取唯一genescope2/web容器的真实Compose标签及挂载，dry-run失败停止。备份原代码、清单、全部Compose文件及旧镜像，增加独立account_data持久化挂载；在迁移已有数据库前先做一致性备份，只重建web。保留原网关/TLS/认证及既有数据卷。健康检查会等待服务就绪，再验证API、冻结模型及Secure Cookie。

部署记录保留在实际输出的/root/genescope-accounts-XXXXXX。若失败，按ROLLBACK.md恢复，不运行down -v，不删除账户库或实验记录。数据库和服务器文件只在用户实际执行上述命令后变更；源码打包不等于已部署。

通过服务器原HTTPS地址执行两个独立用户的注册、完整游戏、个人历史与重启验证，并检查研究、数据集、旧模型预测和试玩。生产使用Secure Cookie，不能把本地HTTP配置用于公开服务器。完整接口和边界见API.md。
