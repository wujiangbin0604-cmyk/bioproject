# 代码、数据、模型与素材的许可范围

核查日期：2026年11月16日。项目所有者已在本次会话明确确认：其有权授权的原创项目代码采用MIT。正式全文见根目录LICENSE；仓库中的第三方内容不因该决定而改变原有许可。

2026年12月14日复核：保持既有授权范围。UCI官方页面仍标示CC BY 4.0；GEO原始矩阵由用户按官方来源获取，不随源码运行ZIP再分发。最终课程Word/PDF及个人封面只进入作者本地提交目录。依赖和既有模型继续按下表的独立范围处理；本轮审计见[许可审计](final_submission/LICENSE_AUDIT.md)。

| 内容 | 当前处理 |
|---|---|
| 吴江彬有权授权的原创Python、TypeScript、样式与项目文档 | MIT；权属不清的历史片段不自动视为原创，第三方声明优先 |
| React、Arco Design、ECharts、FastAPI、NumPy、pandas、scikit-learn等依赖 | 各自上游许可继续适用；安装包中的LICENSE/NOTICE保留，不受项目原创代码许可替代 |
| Arco Design Pro模板相关素材 | 保留frontend/ARCO_PRO_LICENSE与ARCO_PRO_NOTICE.md，不移除ByteDance版权 |
| UCI Gene Expression Cancer RNA-Seq数据 | 官方页面标示CC BY 4.0；引用Fiorini（2016）及数据DOI；原始表达矩阵不随源码包分发 |
| GEO队列、患者级样本和下载文件 | 保留具体Series与论文来源；本轮未完整核清各提交者的附加权利范围，因此不统一改标MIT，也不随源码包分发 |
| 冻结模型与新增注册模型 | 作为独立工件保留来源和哈希；不通过代码MIT候选推定模型的再许可范围 |
| 福州大学校名、校徽、论文模板与个人封面信息 | 仅用于本地课程论文；不纳入代码MIT候选授权，不放入源码运行包 |
| 演示截图 | 仅展示本轮本机实际页面；不公开单样本表达CSV；依赖界面与第三方标识的原权利不变 |

上游来源：

- UCI数据及署名：https://archive.ics.uci.edu/dataset/401/gene%2Bexpression%2Bcancer%2Brna%2Bseq
- 数据DOI：https://doi.org/10.24432/C5R88H
- GEO说明：https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html（本轮访问遇到验证码，页面核验待完成）
- Arco Design Pro MIT：https://github.com/arco-design/arco-design-pro/blob/main/LICENSE

依赖清单由scripts/audit_licenses.py从当前安装包元数据和package-lock.json读取。核查范围为包元数据；第三方单文件权属和未知项目待进一步核实。
