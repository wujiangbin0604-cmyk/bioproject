# GeneScope 3.0.3 候选发布

状态：本地候选，未push、未创建Tag/Release、未部署。

统一12月14日最终课程论文（基于13日稿补致谢，36页），同步匿名正文和Word/PDF摘要，保留11日及13日历史版本。为单用户科研任务增加回环API边界与公网代理拒绝规则；保留现有账户及游戏模型。包含当前DNA动画。正式科研数据、模型、划分、种子、图表和结论冻结。

本地包：GeneScope3-local-v3.0.3.zip；服务器更新包：GeneScope3_Agent_v3.0.3.zip。均含源码、前端成品、公开匿名正文、统计与校验脚本；均排除私有Word/PDF、作者封面、账户库、密钥、原始矩阵和动态实验。摘要见SHA256SUMS.txt与RELEASE_MANIFEST.json。

验证与限制见[最终验收](final_submission/FINAL_ACCEPTANCE_REPORT.md)。原v3.0.2保持不变。作者确认后执行：

```powershell
git push -u origin release/genescope-final-submission
git tag -a v3.0.3 -m "GeneScope 3.0.3 final submission"
git push origin v3.0.3
gh release create v3.0.3 --verify-tag --title "GeneScope 3.0.3" --notes-file docs/RELEASE_v3.0.3.md <本地ZIP> <服务器ZIP> <SHA256SUMS.txt> <RELEASE_MANIFEST.json>
```

应先审阅并合并整改分支，再按确认的提交创建Tag。服务器更新ZIP仅生成，部署与数据库备份恢复须作者确认后按部署文档执行。
