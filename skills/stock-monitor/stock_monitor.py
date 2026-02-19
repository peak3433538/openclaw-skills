#!/usr/bin/env python3
"""A股实时行情监控 - 支持飞书推送"""
import requests
import json
import os
import sys

# 尝试加载配置
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

def load_config():
    """加载配置文件"""
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'r') as f:
            return json.load(f)
    return None

def get_stock_price(code):
    """获取A股实时行情"""
    # 判断市场
    if code.startswith('6'):
        secid = f"1.{code}"  # 上海
    else:
        secid = f"0.{code}"  # 深圳/北京
    
    url = "https://push2.eastmoney.com/api/qt/stock/get"
    params = {
        "secid": secid,
        "fields": "f43,f44,f45,f46,f47,f48,f50,f55,f57,f58,f60,f162,f169,f170"
    }
    
    try:
        resp = requests.get(url, params=params, timeout=10)
        data = resp.json()
        d = data.get("data", {})
        
        if not d:
            return {"error": f"未找到股票 {code}"}
        
        current = d.get("f43", 0) / 1000
        prev_close = d.get("f60", 0) / 1000
        change = current - prev_close
        change_pct = (change / prev_close * 100) if prev_close > 0 else 0
        
        return {
            "code": d.get("f57"),
            "name": d.get("f58"),
            "current": current,
            "high": d.get("f44", 0) / 1000,
            "low": d.get("f45", 0) / 1000,
            "open": d.get("f46", 0) / 1000,
            "prev_close": prev_close,
            "change": change,
            "change_pct": change_pct,
            "volume": d.get("f47", 0),
            "amount": d.get("f48", 0),
            "turnover": d.get("f50", 0),
            "pe": d.get("f162", 0),
        }
    except Exception as e:
        return {"error": str(e)}

def format_stock_msg(stocks):
    """格式化股票消息"""
    messages = ["📊 A股实时行情\n"]
    
    for stock in stocks:
        if "error" in stock:
            messages.append(f"❌ {stock['error']}")
            continue
        
        sign = "📈" if stock["change"] >= 0 else "📉"
        change_color = "🟢" if stock["change"] >= 0 else "🔴"
        
        messages.append(
            f"{change_color} {stock['name']} ({stock['code']})\n"
            f"   当前: {stock['current']:.2f} | "
            f"{sign} {stock['change']:+.2f} ({stock['change_pct']:+.2f}%)\n"
        )
    
    return "\n".join(messages)

def get_token(app_id, app_secret):
    """获取飞书token"""
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    resp = requests.post(url, json={"app_id": app_id, "app_secret": app_secret}, timeout=10)
    return resp.json().get("tenant_access_token")

def send_feishu(token, group_chat_id, message):
    """发送到飞书群"""
    url = "https://open.feishu.cn/open-apis/im/v1/messages"
    params = {"receive_id_type": "chat_id"}
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    data = {
        "receive_id": group_chat_id,
        "msg_type": "text",
        "content": json.dumps({"text": message})
    }
    
    resp = requests.post(url, params=params, headers=headers, json=data, timeout=30)
    return resp.json()

def main():
    config = load_config()
    
    # 如果没有配置，从命令行参数或环境变量获取
    if not config:
        # 尝试从命令行参数获取股票代码
        if len(sys.argv) > 1:
            codes = [sys.argv[1]]
        else:
            # 默认股票
            codes = ["600519", "000001", "300750"]
    else:
        codes = config.get("stocks", ["600519"])
        feishu_config = config.get("feishu", {})
        app_id = feishu_config.get("app_id", os.environ.get("FEISHU_APP_ID"))
        app_secret = feishu_config.get("app_secret", os.environ.get("FEISHU_APP_SECRET"))
        group_chat_id = feishu_config.get("group_chat_id", os.environ.get("FEISHU_GROUP_CHAT_ID"))
    
    # 获取股票行情
    stocks = []
    for code in codes:
        stock = get_stock_price(code)
        if "error" not in stock:
            stocks.append(stock)
    
    message = format_stock_msg(stocks)
    print(message)
    
    # 如果配置了飞书，发送消息
    if config and app_id and app_secret and group_chat_id:
        token = get_token(app_id, app_secret)
        if token:
            result = send_feishu(token, group_chat_id, message)
            if result.get("code") == 0:
                print("\n✅ 已推送到飞书群")
            else:
                print(f"\n❌ 推送失败: {result}")
        else:
            print("\n❌ 获取飞书Token失败")

if __name__ == "__main__":
    main()
