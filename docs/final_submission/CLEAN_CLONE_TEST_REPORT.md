# 独立克隆与运行

状态：PASS（本地运行范围）；Docker实际COPY：BLOCKED。

从远程HTTPS完整克隆至独立目录genescope_final_clean_20261214，基准eace409；仅叠加经过审查的源码和文档整改，不复制原环境、账户库、数据缓存或训练记录。Python3.14.0新建fresh_venv314，安装requirements-local.lock.txt、backend/requirements-test.txt和科学计算依赖；npm ci按锁文件安装。Python/前端精确安装记录附后。

TypeScript PASS，前端32/32 PASS，Vite生产构建PASS（保留共享chunk超过500kB提示）。完整后端+部署回归245通过、0失败、4条件缺失；补测5通过，补齐GSE4290和Docker忽略规则依赖，Docker引擎缺失仍BLOCKED。另30项最终边界回归通过。唯一用例数量按后续合并表计，重复执行不累加。

首轮3.12环境出现模型版本拒绝；低磁盘导致真实训练准入失败。日志全部保留；仅清理本轮生成的多余环境、扫描临时副本，资源标准没有下调。修正至3.14并恢复磁盘空间后完整重测。真实浏览器训练曾因内存不足被拒绝，保留失败任务；资源允许后真实GSE45827 ANOVA20一次新实验通过，界面、SSE、报告预览/下载、论文、导航和手机布局检查均通过。

浏览器pageerror为0；记录一条预期409资源未就绪响应（实验分析页面空状态），不删除控制台记录。最终论文再次同步后的下载以SHA-256核对。真实服务重启、包解压启动结果见package_checks.json和restart_check.json。

未执行正式72项训练，也未在服务器部署。
