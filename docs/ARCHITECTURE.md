# 目标架构与整合决策

## 目标
保留自研 Next.js 产品 UI；API 层统一任务、身份、权限、审计和文件交付；解析/媒体处理引擎以适配器方式隔离。

## 组件
- `web`: Next.js；浏览器只访问同源 `/api/*`，由 Next rewrite 转发到内部 API 服务。
- `api`: FastAPI；负责 URL 规范化、用户权限、配额、任务创建、状态查询和下载授权。
- `worker`: Celery worker；执行引擎任务，不直接接受浏览器请求。
- `postgres`: 用户、任务、媒体资源、文件元数据、平台能力、审计日志。
- `redis`: broker/cache；需要配置密码、私网访问和持久化策略。
- `media_data`: 私有任务文件卷；不公开目录浏览。
- `engines`: `MediaEngine` 接口；当前启用 yt-dlp；未来按许可选择 gallery/image adapter。
- `ffmpeg`: 独立媒体处理能力，按明确的构建许可证分发。

## 引擎路由
1. `security.validate_public_url` 先做 scheme/hostname/allowlist 预检查。
2. `engine_for_url` 选择 adapter。
3. adapter 只返回白名单元数据字段，不把直链 URL 暴露到前端。
4. 下载接口只接受 `max_height` / `audio_only` 等枚举化参数，不接受用户传入任意 yt-dlp 表达式或文件路径。
5. 下载文件当前通过 UUID 任务 ID定位并检查路径位于私有卷；真正的用户授权/所有权检查仍待身份系统接入。

## 当前整合
- 已把 yt-dlp 调用抽取到 `YtDlpEngine`，任务层不再直接绑定具体引擎。
- 前端改为同源 `/api` 请求，Next.js server-side rewrite 转发到 Docker 内部 API。
- 首页和多链接工具页共用任务卡片，支持批量任务状态轮询、清晰度上限和仅音频下载。
- 下载格式由服务端生成 yt-dlp selector，避免浏览器提交任意格式表达式。

## 后续插件
- 图片/图集：评估 gallery-dl GPL-2.0-only；优先使用独立 worker/容器，先做法律评估和安全沙箱，不将 GPL 代码复制进主应用。
- Cobalt：API AGPL-3.0，Web CC BY-NC-SA 4.0；当前不接入主代码。
- 管理后台：独立 `/admin`，RBAC + TOTP；审计操作写入 append-only audit log。
- 音视频工具：FFmpeg worker，限制输入大小、时长、并发、CPU、内存和磁盘空间。

## 上线前必须补齐
1. 身份认证和每任务所有权检查。
2. SSRF 防护：仅做 DNS 预检不够；应采用受控 egress proxy/网络策略，在每次连接时拒绝私网、回环、链路本地和保留 IP，限制端口并防止 DNS rebinding。
3. 数据库 Alembic migrations（已新增初始迁移；后续 schema 变更必须新增 revision，不再依赖 `create_all`）。
4. 速率限制、并发/队列/文件大小/运行时/存储配额。
5. 自动清理和孤儿文件回收。
6. 单元、集成、Docker smoke tests；固定依赖版本并生成 SBOM。
7. TLS、密钥管理、日志脱敏、备份恢复和监控。


## 阶段 4：身份和管理
- `users` 表：邮箱、Argon2 密码哈希、role、active 状态。
- JWT 通过 HttpOnly SameSite Cookie 保存；前端同源 API 请求自动携带。
- `parse_tasks.user_id` 关联用户；任务详情、下载、文件接口均按 owner 过滤。
- `/api/v1/admin/*` 使用管理员依赖保护。
- Redis Lua 原子计数用于注册、登录、解析限流。
- `0002_users` Alembic revision 创建用户表并增加任务归属字段。
