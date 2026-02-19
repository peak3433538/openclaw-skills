#!/usr/bin/env python3
"""视频下载与压缩工具"""
import os
import sys
import json
import subprocess
import requests

# 配置路径
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

def load_config():
    """加载配置"""
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'r') as f:
            return json.load(f)
    return {}

def get_token(app_id, app_secret):
    """获取飞书token"""
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    resp = requests.post(url, json={"app_id": app_id, "app_secret": app_secret}, timeout=10)
    return resp.json().get("tenant_access_token")

def download_video(url, output_path=None):
    """使用yt-dlp下载视频"""
    # 获取视频信息
    info_cmd = ["yt-dlp", "--dump-json", "--no-playlist", url]
    try:
        info_result = subprocess.run(info_cmd, capture_output=True, text=True, timeout=30)
        if info_result.returncode == 0:
            import json
            info = json.loads(info_result.stdout)
            site = info.get("extractor", "unknown").replace("-", "_")
            title = info.get("title", "video")[:50]  # 限制标题长度
            # 清理文件名中的非法字符
            title = "".join(c for c in title if c.isalnum() or c in " _-").strip()
            output_path = f"/tmp/{site}_{title}.mp4"
    except:
        output_path = "/tmp/video.mp4"
    
    cmd = [
        "yt-dlp",
        "--no-warnings",
        "-o", output_path,
        url
    ]
    
    print(f"下载视频: {url}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"下载失败: {result.stderr}")
        return None
    
    return output_path

def compress_video(input_path, output_path, max_size_mb=25):
    """压缩视频到指定大小"""
    print(f"压缩视频: {input_path} -> {output_path}")
    
    cmd = [
        "ffmpeg",
        "-i", input_path,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "28",
        "-c:a", "aac",
        "-b:a", "64k",
        "-fs", f"{max_size_mb}M",
        "-y",
        output_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"压缩失败: {result.stderr}")
        return None
    
    return output_path

def send_to_feishu(token, group_chat_id, file_path, message="视频"):
    """发送视频到飞书群"""
    # 先上传文件
    url = "https://open.feishu.cn/open-apis/im/v1/files"
    headers = {"Authorization": f"Bearer {token}"}
    
    file_size = os.path.getsize(file_path)
    file_name = os.path.basename(file_path)
    
    print(f"上传视频: {file_name} ({file_size/1024/1024:.1f}MB)")
    
    with open(file_path, 'rb') as f:
        files = {
            'file_type': (None, 'stream'),
            'file_name': (None, file_name),
            'file': (file_name, f, 'video/mp4')
        }
        resp = requests.post(url, headers=headers, files=files, timeout=300)
        result = resp.json()
    
    if result.get("code") != 0:
        print(f"上传失败: {result}")
        return False
    
    file_key = result["data"]["file_key"]
    print(f"文件key: {file_key}")
    
    # 发送消息
    url = "https://open.feishu.cn/open-apis/im/v1/messages"
    params = {"receive_id_type": "chat_id"}
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    data = {
        "receive_id": group_chat_id,
        "msg_type": "media",
        "content": json.dumps({"file_key": file_key})
    }
    
    resp = requests.post(url, params=params, headers=headers, json=data, timeout=30)
    result = resp.json()
    
    if result.get("code") == 0:
        print("发送成功!")
        return True
    else:
        print(f"发送失败: {result}")
        return False

def main():
    if len(sys.argv) < 2:
        print("用法: python3 video_download.py <视频URL> [--send]")
        print("示例: python3 video_download.py https://m.toutiao.com/is/xxxxx/")
        sys.exit(1)
    
    url = sys.argv[1]
    send = "--send" in sys.argv
    
    # 下载视频
    video_path = download_video(url)
    if not video_path:
        print("下载失败")
        sys.exit(1)
    
    print(f"下载完成: {video_path}")
    
    # 生成输出文件名
    base_name = os.path.basename(video_path).replace(".mp4", "")
    compressed_path = f"/tmp/{base_name}_compressed.mp4"
    
    config = load_config()
    max_size = config.get("max_size_mb", 25)
    
    # 检查文件大小
    file_size = os.path.getsize(video_path)
    if file_size > max_size * 1024 * 1024:
        # 需要压缩
        compressed_path = video_path.replace(".mp4", "_compressed.mp4")
        compress_video(video_path, compressed_path, max_size)
        video_path = compressed_path
    
    if send and config.get("feishu"):
        # 发送到飞书
        feishu = config["feishu"]
        token = get_token(feishu["app_id"], feishu["app_secret"])
        if token:
            send_to_feishu(token, feishu["group_chat_id"], video_path)
        else:
            print("获取飞书Token失败")

if __name__ == "__main__":
    main()
