# 上游项目清单与采用方式

本项目保留自研 Next.js 前端和 FastAPI 业务 API。下列仓库作为代码/架构审查对象；除 yt-dlp 依赖外，本次没有将这些仓库的整套源码直接复制进项目。

| 仓库 | 用途 | 许可证审查 | 本项目决定 |
|---|---|---|---|
| https://github.com/JustAyden/YTDL-UI | yt-dlp 下载 UI、任务进度、管理员安全配置 | MIT | 参考功能和安全能力；需要复用具体代码时保留版权与 MIT 文本 |
| https://github.com/star1133/media-downloader | FastAPI 队列、yt-dlp/gallery-dl/aria2/FFmpeg 选择、出口网络安全 | MIT | 参考架构；当前抽取独立 `MediaEngine` 接口，没有复制其代码 |
| https://github.com/imputnet/cobalt | 多平台 API 和独立 Web 前端 | API AGPL-3.0；Web CC BY-NC-SA 4.0 | 不合并源码；只研究接口边界 |
| https://github.com/alexta69/metube | Docker + yt-dlp 队列 | AGPL-3.0 | 只研究运行方式 |
| https://github.com/jermsmit/snare | yt-dlp/gallery-dl 自动路由、文件浏览 | 根目录未找到 LICENSE | 不复制代码，除非取得许可 |
| https://github.com/mikf/gallery-dl | 图片/图集提取器 | GPL-2.0-only | 当前不打包；未来若引入，独立进程/容器并完成 GPL 分发义务审查 |

## 当前真正集成的引擎
- `yt-dlp[default]==2026.12.06`：元数据提取和媒体下载。
- `FFmpeg`：Docker backend 镜像内安装，用于合并/媒体处理能力。
- Deno：作为 yt-dlp 的 JavaScript runtime。

## 下一批候选
- 图片/图集：gallery-dl（需先完成 GPL 方案审查）。
- 直接 HTTP 文件：aria2（单独评估许可证、路径安全和出站访问限制）。
- 音视频转文字：独立 ASR provider adapter；不绑定某一家服务。
- 管理后台：自研 RBAC + TOTP；可参考 YTDL-UI 的安全功能，不复制品牌或 UI。
