import requests
import asyncio
import time
import random
from tokens import tokens
from requests.packages.urllib3.exceptions import InsecureRequestWarning

# 禁用不安全请求的警告
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

# 代理设置
proxy_host = "45.252.59.139"
proxy_port = "6165"
proxy_user = "Maomaomao77"
proxy_pass = "Maomaomao77"

proxies = {
    "http": f"http://{proxy_user}:{proxy_pass}@{proxy_host}:{proxy_port}",
    "https": f"http://{proxy_user}:{proxy_pass}@{proxy_host}:{proxy_port}"
}

async def test_token(token, max_retries=3):
    headers = {
        "Authorization": token,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    for attempt in range(max_retries):
        try:
            r = requests.get(
                "https://discord.com/api/v10/users/@me", 
                headers=headers, 
                verify=False,
                timeout=30,
                proxies=proxies
            )
            
            if r.status_code == 200:
                print(f"[✓] Token valid: {token[:20]}...")
                return True
            else:
                print(f"[✗] Token invalid: {token[:20]}... (Status: {r.status_code})")
                return False
                
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"[!] Attempt {attempt + 1} failed for {token[:20]}...: {str(e)}")
                time.sleep(2)  # 等待2秒后重试
                continue
            else:
                print(f"[!] All attempts failed for {token[:20]}...: {str(e)}")
                return False

async def test_all_tokens():
    results = []
    for token in tokens:
        result = await test_token(token)
        results.append(result)
        # 在每个请求之间添加2-4秒的随机延迟
        delay = random.uniform(2, 4)
        time.sleep(delay)
    
    valid_count = sum(results)
    print(f"\nResults Summary:")
    print(f"Valid tokens: {valid_count}")
    print(f"Invalid tokens: {len(tokens) - valid_count}")

if __name__ == "__main__":
    asyncio.run(test_all_tokens())
