# 账户增量更新回滚

使用deploy_accounts.sh实际输出的/root/genescope-accounts-XXXXXX，其中必须有context.json和apply-result.json。不要使用仅供首次提取的genescope-accounts-launch目录。

```bash
# 将此路径替换为部署输出的真实目录
bash /root/genescope-accounts-XXXXXX/rollback_accounts.sh /root/genescope-accounts-XXXXXX
```

工具校验旧备份与当前发布摘要，恢复旧代码/前端/清单和保存的旧镜像；保留账户数据库、备份及其他数据卷，不自动回退数据库以免丢失新用户/成绩。旧版本没有账户入口时，数据仍保留，可在修复再升级后访问。

回滚后检查原HTTPS、API健康、冻结模型、研究页及试玩。只有在停止所有写入并另行保存当前DB/WAL/SHM后，管理员才可根据明确的数据损失范围决定是否恢复某个数据库备份；不能直接覆盖运行中的SQLite文件。
