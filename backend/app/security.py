import ipaddress
import socket
from urllib.parse import urlparse

# Only explicitly reviewed public platform domains are accepted.
ALLOWED_SUFFIXES = {
    "youtube.com", "youtu.be", "tiktok.com", "instagram.com",
    "x.com", "twitter.com", "facebook.com", "threads.net",
    "bilibili.com", "b23.tv", "xiaohongshu.com", "xhslink.com",
    "pinterest.com", "reddit.com", "twitch.tv", "vimeo.com",
    "soundcloud.com", "weibo.com", "weixin.qq.com",
}

def validate_public_url(raw: str) -> str:
    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("只支持 http 或 https 链接")
    if parsed.username or parsed.password:
        raise ValueError("链接中不允许包含用户名或密码")
    try:
        port = parsed.port
    except ValueError:
        raise ValueError("链接端口无效")
    if port not in {None, 80, 443}:
        raise ValueError("暂不支持非标准网络端口")

    try:
        host = parsed.hostname.encode("idna").decode("ascii").lower().rstrip(".")
    except UnicodeError:
        raise ValueError("链接域名无效")
    if host == "localhost" or host.endswith((".localhost", ".local")):
        raise ValueError("不允许访问本机或内网地址")
    if not any(host == suffix or host.endswith("." + suffix) for suffix in ALLOWED_SUFFIXES):
        raise ValueError("暂不支持该网站域名")

    try:
        addresses = socket.getaddrinfo(host, port or (443 if parsed.scheme == "https" else 80),
                                       type=socket.SOCK_STREAM)
    except socket.gaierror:
        raise ValueError("无法解析链接域名")
    if not addresses:
        raise ValueError("链接域名没有可用地址")
    for item in addresses:
        try:
            ip = ipaddress.ip_address(item[4][0])
        except ValueError:
            raise ValueError("域名解析结果无效")
        if not ip.is_global:
            raise ValueError("不允许访问内网、回环或保留 IP")
    return host
