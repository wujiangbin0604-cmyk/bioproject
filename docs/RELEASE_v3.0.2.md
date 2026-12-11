# GeneScope 3.0.2

发布日期：2026年12月11日。Autonomous Bioinformatics Research Agent。

## 论文证据与提交文件

- 公开PANCAN分类、稳定性、融合、配对纠错及六模型保留评价五份统计CSV，共134行；记录原始来源、原始摘要及公开文件摘要。
- 更新论文附录、平台静态正文与统计下载入口。课程论文保留35页、10图、12表、20条参考文献。
- 论文校验清单升级为schema 2，明确公开文件与本地Word/PDF提交文件的名称、发布范围、字节数及SHA-256。三份历史运行记录固定原始字节，外部核验与论文证据引用一致。
- 新增标准库核验命令`python scripts/verify_paper_submission.py`；Linux、Windows CI和两个发布包均包含公开论文及完整科研证据。
- 本机144项后端回归全部通过，涵盖真实子进程训练、模型预测、重启、取消与发布路径边界。

[论文与统计文件](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.2/paper/public/README.md) · [统计来源清单](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.2/paper/public/evidence/manifest.json) · [后端回归](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.2/reports/agent3/submission-v3.0.2-tests.xml)

## 下载与核验

|附件|用途|
|---|---|
|GeneScope3-local-v3.0.2.zip|本地运行源码、前端成品、公开论文与科研证据|
|GeneScope3_Agent_v3.0.2.zip|源码、前端成品、公开论文、科研证据与服务器更新|
|各ZIP对应的.sha256|整个压缩包的SHA-256|

解压后运行：

```powershell
python scripts/verify_paper_submission.py
python genescope.py setup
.\start_agent.cmd
```

作者本机可使用`python scripts/verify_paper_submission.py --private-dir paper/genescope3_optimization_20261206`核验课程提交版Word/PDF。课程提交同时附上本机PDF与本仓库或Release链接。

[v3.0.2 Release](https://github.com/wujiangbin0604-cmyk/bioproject/releases/tag/v3.0.2) · [本地使用](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.2/docs/LOCAL_USE.md) · [服务器部署](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.2/docs/agent3/DEPLOYMENT.md)
