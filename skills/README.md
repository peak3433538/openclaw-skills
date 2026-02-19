# OpenClaw 技能集

这些技能可以独立使用，也可以通过 ClawdHub 安装。

## 技能列表

### 1. stock-monitor (股票监控)
A股实时行情监控，支持定时推送到飞书群。

**功能：**
- A股实时行情查询
- 多股票同时监控  
- 定时自动推送
- 飞书群推送

**安装：**
```bash
cd skills/stock-monitor
pip3 install requests
cp config.example.json config.json
# 编辑 config.json 填入你的飞书配置
```

**使用：**
```bash
python3 stock_monitor.py 600519  # 查询指定股票
python3 stock_monitor.py         # 查询配置中的所有股票
```

### 2. video-download (视频下载)
从今日头条、抖音等平台下载视频，支持压缩后发送到飞书群。

**功能：**
- 今日头条视频下载
- 抖音视频下载（需cookie）
- 视频压缩
- 飞书群推送

**安装：**
```bash
pip3 install yt-dlp requests
apt install ffmpeg  # 或 brew install ffmpeg
```

**使用：**
```bash
python3 video_download.py "https://m.toutiao.com/is/xxxxx/"
python3 video_download.py "https://m.toutiao.com/is/xxxxx/" --send
```

## 直接使用

如果不需要通过 ClawdHub，可以直接克隆这个仓库：
```bash
git clone https://github.com/你的用户名/openclaw-skills.git
cd openclaw-skills
```

然后根据每个技能的 README 进行配置。

## 通过 ClawdHub 安装

```bash
clawdhub install stock-monitor
clawdhub install video-download
```

## 发布更新

```bash
clawdhub publish ./stock-monitor --slug stock-monitor --name "股票监控助手"
```
