# 拾流（Shiliu Media Kit）

统一的多平台媒体解析与处理工作台。

本仓库提供完整项目源码包：`shiliu-media-kit-publication.zip`。下载后解压即可查看前后端、Docker 配置及工程文档。

## 技术栈

Next.js、FastAPI、PostgreSQL、Redis、Celery、yt-dlp、FFmpeg。

## Docker 启动

1. 解压源码包。
2. 复制 `.env.example` 为 `.env` 并配置强随机密钥和管理员密码。
3. 运行 `docker compose up --build -d`。
4. 打开 `http://localhost:3000`。

当前为开发整合版本。公网部署前须完成安全加固、许可证核查和端到端测试。请遵守各平台条款及第三方组件许可证，仅处理你有权访问和保存的内容。

详细说明见源码包内的 `docs/`、`NOTICE.md` 和许可证审查文件。
