# 版本与发布

- 按实际改动选择语义化版本；核对根 `package.json`、`/api/version`、部署示例和 `CHANGELOG.md`，确认标签指向预期提交。
- 发布前检查工作区、远端分支和标签、CI、测试、镜像来源、部署目标及回滚方法；不要覆盖其他人的变更。
- GitHub `v*` 标签触发镜像构建；个人线上实例通过 **Gitea Webhook → Dokploy GitOps**（`compose.production.yml`，`main` 分支 `push` 自动触发）构建部署，不再依赖旧定时器或 K3s 发布器。
- 仓库 `docker-compose.yml` 仅用于单机默认卷自部署；`compose.production.yml` 为参数化外置网络生产模板，不得写入私有平台名、网络名、端口或凭据。
- 本机没有 Docker 守护进程；需要临时容器构建时按用户提供的 WSL 主机约定执行。不要提交个人部署凭据或把私有地址写入公共示例。
- 发布后核对 Dokploy 部署记录、目标容器健康检查和受影响的实际功能；如检查失败，报告状态与回滚选择。
