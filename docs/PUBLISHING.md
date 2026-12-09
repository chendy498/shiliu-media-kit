# GitHub 发布

建议仓库：`chendy498/shiliu-media-kit`（公开仓库）。

在 GitHub 上创建一个空的 Public repository，名称填写 `shiliu-media-kit`。不要勾选自动生成 README、License 或 .gitignore（本目录已包含 README 和 .gitignore）。

然后在本目录运行：

```bash
git init
git add .
git commit -m "Initial Shiliu Media Kit release"
git branch -M main
git remote add origin https://github.com/chendy498/shiliu-media-kit.git
git push -u origin main
```

也可以安装并登录 GitHub CLI 后运行：

```bash
gh auth login
gh repo create chendy498/shiliu-media-kit --public --source=. --remote=origin --push
```

发布前请确定项目许可证策略。当前未添加根目录 `LICENSE`，意味着尚未向公众授予项目整体的开源再许可；第三方依赖仍受各自许可证约束。不要删除 `NOTICE.md`、`docs/LICENSE_AUDIT.md` 或 `docs/UPSTREAMS.md`。
