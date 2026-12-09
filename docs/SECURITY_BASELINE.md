# 安全基线（阶段 4）

## 本阶段已实现
- Argon2 密码哈希（pwdlib 推荐配置），密码不以明文存储。
- JWT 会话通过 HttpOnly、SameSite=Lax Cookie 保存；默认有效期 60 分钟。
- 生产环境启动检查：要求至少 40 位 JWT_SECRET，且必须启用 Secure Cookie。
- 用户注册/登录接口基于 Redis 的 IP / 账户维度限流；Redis 故障时认证入口 fail-closed。
- Cookie 鉴权的写请求检查 Origin；跨站来源不在 CORS allowlist 时拒绝。
- 解析任务绑定 user_id；普通用户只能查询、下载自己的任务。
- 管理员 API 使用 role=admin 依赖；可查看概览、用户、任务，并停用/启用用户。
- 管理员只在显式配置 ADMIN_EMAIL + ADMIN_PASSWORD 时启动种子；密码至少 12 位。
- 用户注册、登录、任务创建、批量解析均有基础限流。
- URL 预检拒绝非 HTTP(S)、URL 内嵌凭据、非标准端口、非公网 IP 和非 allowlist 域名。

## 上线前仍必须完成
1. **SSRF/重绑定**：DNS 预检不能阻止 DNS rebinding、HTTP 重定向到内网、或解析器内部二次请求。生产 worker 必须通过受控 egress proxy / 网络策略访问外网；代理对每次连接及每次重定向重新解析并拒绝 loopback、RFC1918、link-local、ULA、保留地址，且只允许必要端口。worker 不应拥有访问数据库管理网段以外的任意内网权限。
2. **会话管理**：当前 JWT 是无状态会话，退出仅清除浏览器 Cookie；已泄露 token 最长可用到过期。生产应增加 refresh token rotation / session revocation 表。
3. **注册流程**：尚无邮箱验证、密码重置、MFA、账户删除和隐私数据导出流程。
4. **管理后台**：当前为最小用户/任务运维面板，尚无审计日志、管理员二次验证、敏感操作确认和细粒度 RBAC。
5. **配额**：尚未实现用户级存储配额、每日下载额度、媒体大小/时长限制和任务并发配额。
6. **文件安全**：需要文件类型检测、恶意文件扫描、下载响应速率限制、过期清理和孤儿文件回收。
7. **部署**：只允许 HTTPS；设置真实 CORS_ORIGINS；代理必须覆盖而不是追加转发头；不要把 PostgreSQL/Redis/API 暴露到公网。
8. **运营**：增加审计日志、告警、备份恢复演练、依赖漏洞扫描和 SBOM。

## 重要
本阶段完成的是应用层基础安全控制，不代表已经通过生产级渗透测试。尤其 SSRF egress 控制是公网开放前的阻断项。
