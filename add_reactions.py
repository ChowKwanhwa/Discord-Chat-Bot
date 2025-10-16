import requests
import time
import random
from requests.packages.urllib3.exceptions import InsecureRequestWarning
from tokens import tokens

# 禁用不安全请求的警告
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

# Discord API 配置
CHANNEL_ID = "1328903643692531772"
MESSAGE_ID = "1335095464189493349"
EMOJI = "👀"  # 你可以修改这个表情符号

def get_headers(token):
    """生成请求头"""
    return {
        'Authorization': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

def add_reaction(token):
    """添加表情反应"""
    url = f'https://discord.com/api/v9/channels/{CHANNEL_ID}/messages/{MESSAGE_ID}/reactions/{EMOJI}/@me'
    headers = get_headers(token)
    
    try:
        response = requests.put(
            url,
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 204:  # Discord API 返回204表示成功
            print(f"[✓] Token {token[:20]}... 成功添加表情")
            return True
        else:
            error_message = ""
            try:
                error_data = response.json()
                error_message = f" - {error_data.get('message', '未知错误')}"
            except:
                pass
            
            print(f"[✗] Token {token[:20]}... 添加表情失败 (Status: {response.status_code}){error_message}")
            
            # 如果是rate limit，等待指定时间
            if response.status_code == 429:
                retry_after = response.json().get('retry_after', 5)
                print(f"Rate limited, 等待 {retry_after} 秒...")
                time.sleep(retry_after)
                # 重试
                return add_reaction(token)
                
            return False
            
    except Exception as e:
        print(f"[!] Token {token[:20]}... 发生错误: {str(e)}")
        return False

def main():
    print(f"开始为消息添加 {EMOJI} 表情...")
    print(f"Channel ID: {CHANNEL_ID}")
    print(f"Message ID: {MESSAGE_ID}")
    
    success_count = 0
    
    # 随机打乱token顺序
    shuffled_tokens = random.sample(tokens, len(tokens))
    
    for token in shuffled_tokens:
        if add_reaction(token):
            success_count += 1
        
        # 添加随机延迟（2-4秒）
        delay = random.uniform(2, 4)
        print(f"等待 {delay:.1f} 秒...")
        time.sleep(delay)
    
    print(f"\n完成!")
    print(f"成功: {success_count}/{len(tokens)}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n脚本被用户停止")
    except Exception as e:
        print(f"\n脚本发生错误: {str(e)}")
