# 拾流（Shiliu Media Kit）

统一的多平台媒体解析与处理工作台。

<<<<<<< HEAD
**技术栈：** Next.js、FastAPI、PostgreSQL、Redis、Celery、yt-dlp、FFmpeg、Deno。

## 功能状态

- 单链接解析与媒体元数据提取：已接入 yt-dlp adapter
- 多链接任务创建与轮询：已实现基础流程
- 媒体下载任务与文件服务：已实现基础流程
- 用户注册、登录、任务归属：已实现基础版本
- 管理员概览、用户启停、任务查询：已实现基础版本
- 图集引擎、主页/频道/播放列表批处理、ASR、媒体嗅探：规划中

具体平台可用性受上游解析器、平台策略和资源访问权限影响。仅处理你有权访问和保存的内容；不绕过 DRM、付费墙、登录限制或访问控制。

## 本地 Docker 启动

1. 复制 `.env.example` 为 `.env`。
2. 设置唯一的 `POSTGRES_PASSWORD`、至少 40 位随机 `JWT_SECRET`、`ADMIN_EMAIL` 和强 `ADMIN_PASSWORD`。
3. 执行：

   ```bash
   docker compose up --build -d
   ```

4. 打开 `http://localhost:3000`。

本地开发可设置 `COOKIE_SECURE=false`。生产环境必须使用 HTTPS，并设置 `APP_ENV=production`、`COOKIE_SECURE=true`、真实 `CORS_ORIGINS` 和强随机密钥。PostgreSQL、Redis、API 不应直接暴露到公网。

## 文档

- `docs/ARCHITECTURE.md`：系统架构
- `docs/FEATURE_ROADMAP.md`：功能规划与状态
- `docs/SECURITY_BASELINE.md`：安全基线及上线阻断项
- `docs/LICENSE_AUDIT.md`：第三方许可证审查
- `docs/UPSTREAMS.md`：上游项目及采用方式
- `docs/SOURCE_AUDIT.md`：代码审查记录
- `NOTICE.md`：第三方组件与设计参考说明

## 重要限制

当前版本是开发整合版。受控网络出口、DNS rebinding/重定向防护、会话撤销、邮箱验证、MFA、完整审计日志、存储配额、自动清理和生产级端到端测试尚未完成。完成这些工作前，不应开放公网服务。
=======
## 技术栈

Next.js、FastAPI、PostgreSQL、Redis、Celery、yt-dlp、FFmpeg。

## 项目状态

仓库已初始化。完整前后端源码包尚未上传；请勿将当前仓库视为可直接部署的完整版本。源码整合包包含前后端、Docker 配置及工程文档，后续提交将补齐这些文件。

## 安全与合规

当前工程属于开发整合版本。公网部署前须完成安全加固、许可证核查和端到端测试。请遵守各平台条款及第三方组件许可证，仅处理你有权访问和保存的内容。
>>>>>>> 567a8d7802947b5c7fa181e435b4931179d4609f
