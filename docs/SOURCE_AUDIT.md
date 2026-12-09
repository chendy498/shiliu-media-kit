# Shiliu Media Kit — 工程审查记录

审查对象：`shiliu-media-kit-phase3.zip` 解压后的源代码。

## 发现
- Next.js 浏览器端 API base URL 默认 `http://localhost:8000`：部署后指向访问者自己的电脑；改为同源 `/api` + Next rewrite。
- 批量任务前端只保留首个任务 ID：改为保存并轮询所有任务。
- 工具页结果显示仍是占位信息：改为复用统一任务结果卡片。
- 之前下载按钮没有完整展示任务结果/文件状态：新增任务卡片、质量上限选择、视频/音频下载按钮和完成文件链接。
- 前端曾将单个 `format_id` 直接传后端：改为 `max_height` 和 `audio_only`，由后端构造 selector。
- 任务模块直接导入 YoutubeDL：已抽象成 `MediaEngine` 和 registry，后续可扩展不同引擎。
- DNS 预检与 Worker 实际出站请求分离，仍可能 DNS rebinding/redirect SSRF：标记为上线阻断项，必须增加受控 egress proxy/网络策略。
- `create_all` 不会给已存在表添加新列：已加入兼容空库和旧版 `parse_tasks` 表的 Alembic 初始迁移，并将容器启动改为 `alembic upgrade head`。
- 下载 API 无登录/任务所有权验证：当前只适合本地可信开发环境，公网部署前必须补。
- Phase 3 ZIP 含 `__pycache__`：新包已排除生成字节码。

## 当前没有宣称通过
没有 Docker daemon、实际公网平台测试或完整浏览器端构建测试结果，因此不宣称 Docker build、真实平台解析、下载成功或生产安全审计通过。
