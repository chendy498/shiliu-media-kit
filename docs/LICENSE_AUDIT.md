# 开源许可证审查记录

审查日期：2026-12-08。审查对象为对应 GitHub 仓库当前可读取的 LICENSE / README；发布前仍应对固定 commit/tag、传递依赖和 Docker 镜像生成 SBOM 并复核。

| 项目 | 许可证 | 本项目处理方式 |
|---|---|---|
| JustAyden/YTDL-UI | MIT | 可复用独立代码片段/设计思路；复制文件时保留原版权和 MIT 文本。当前未直接复制其代码。 |
| star1133/media-downloader (MaxDL) | MIT | 可复用独立实现；保留版权和许可证。当前采用其 allowlist、队列、限流、safe egress 等架构思路，未复制代码。 |
| imputnet/cobalt API | AGPL-3.0 | 不合并进主代码。若单独部署/修改，需逐项评估 AGPL 对网络服务和修改版本源码提供的义务。 |
| imputnet/cobalt Web | CC BY-NC-SA 4.0 | 不采用其前端代码、图形资产或品牌；非商业条款不适合作为未来可商业化项目的基础。 |
| alexta69/metube | AGPL-3.0 | 仅研究功能和 Docker 运维方式，不复制代码。 |
| jermsmit/snare | 未在仓库根目录找到 LICENSE | 默认视为未授予再利用许可；不复制代码，需作者另行授权。 |
| mikf/gallery-dl | GPL-2.0-only | 作为独立外部工具候选；当前不把其源代码并入本项目，也不在本阶段将其打包进 API 镜像。正式引入前需确认独立进程/容器分发义务并附完整许可证及对应源码。 |
| yt-dlp | Unlicense（上游项目声明） | 作为独立依赖使用；仍需记录版本、上游声明和其依赖许可证。 |
| FFmpeg | LGPL/GPL 取决于构建配置 | 固定构建配置，检查 `ffmpeg -L` 和构建配置；不能笼统声称所有 FFmpeg 构建都是 LGPL。 |

## 重要提醒
- MIT 复用仍需保留版权、许可证文本和变更说明。
- AGPL/GPL 不等于禁止商用；其核心是相应的 copyleft / 源码提供义务。
- 仅将程序拆成不同容器并不能自动保证法律上彼此独立。是否构成衍生作品需要按实际耦合方式判断。
- 这份记录是工程层面的初步审查，不是法律意见。
