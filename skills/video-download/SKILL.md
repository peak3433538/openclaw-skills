---
name: video-download
description: 视频下载与转码工具。支持从今日头条、抖音等平台下载视频，并压缩后发送到飞书群。适用于需要保存视频内容的场景。
---

# 视频下载助手

从各种平台下载视频，支持压缩后发送到飞书群。

## 功能

- ✅ 今日头条视频下载
- ✅ 抖音视频下载（注：需要登录cookie）
- ✅ 视频压缩（ffmpeg）
- ✅ 推送到飞书群

## 安装

```bash
# 安装依赖
pip3 install yt-dlp requests

# 安装 ffmpeg（系统包）
# Ubuntu/Debian: apt install ffmpeg
# CentOS: yum install ffmpeg
# Mac: brew install ffmpeg
```

## 配置（可选）

如果需要推送到飞书：

```bash
cp config.example.json config.json
```

编辑 `config.json`：

```json
{
  "feishu": {
    "app_id": "你的飞书App ID",
    "app_secret": "你的飞书App Secret",
    "group_chat_id": "飞书群ID"
  },
  "max_size_mb": 25
}
```

## 使用

### 下载今日头条视频

```bash
python3 video_download.py "https://m.toutiao.com/is/xxxxx/"
```

### 下载抖音视频（需要cookie）

```bash
# 需要先配置浏览器的cookie，或使用yt-dlp的--cookies-from-browser选项
python3 video_download.py "https://v.douyin.com/xxxxx/" --cookies
```

### 自动压缩并发送到飞书

```bash
python3 video_download.py "https://m.toutiao.com/is/xxxxx/" --send
```

## 支持的平台

| 平台 | 支持情况 | 说明 |
|------|---------|------|
| 今日头条 | ✅ 完全支持 | 直接下载 |
| 抖音 | ⚠️ 需要cookie | 需要登录状态 |
| 西瓜视频 | ✅ 支持 | |
| 微博视频 | ✅ 支持 | |
| YouTube | ✅ 支持 | 需要代理 |

## 注意事项

1. 飞书API对文件大小有限制（30MB），会自动压缩
2. 抖音视频有防下载保护，需要登录cookie
3. 下载大型视频建议先压缩再发送
