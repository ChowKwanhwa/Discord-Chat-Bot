import requests
import json
import time
import random
import csv
import os
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from requests.packages.urllib3.exceptions import InsecureRequestWarning
from tokens import (
    tokens, CHANNEL_ID, MIN_DELAY, MAX_DELAY,
    LOOP_ENABLED, LOOP_DELAY_MIN, LOOP_DELAY_MAX,
    REACTION_PROBABILITY, REPLY_PROBABILITY, CSV_FILE_PATH
)

# 禁用不安全请求的警告
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

# Common emoji reactions
EMOJI_LIST = ['👍', '❤️', '😂', '🔥', '👀', '🚀', '💯', '✨', '🎉', '🙌']

def create_session():
    """Create a requests session with retry mechanism"""
    session = requests.Session()
    
    # Configure retry strategy
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504]
    )
    
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    return session

def get_headers(token):
    """Generate headers for Discord API requests"""
    return {
        'Authorization': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': '*/*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Connection': 'keep-alive'
    }

def send_text_message(session, token, channel_id, message, reply_to=None):
    """Send a text message to Discord channel, optionally as a reply"""
    url = f'https://discord.com/api/v9/channels/{channel_id}/messages'
    headers = get_headers(token)
    
    data = {'content': message}
    if reply_to:
        data['message_reference'] = {
            'message_id': reply_to,
            'channel_id': channel_id,
            'fail_if_not_exists': False
        }
    
    try:
        response = session.post(url, headers=headers, json=data)
        response.raise_for_status()
        print(f"Successfully sent message: {message[:30]}...")
        return response.json().get('id')
    except Exception as e:
        print(f"Failed to send message. Error: {str(e)}")
        return None

def send_file_message(session, token, channel_id, file_path, message_type, reply_to=None):
    """Send a file message to Discord channel, optionally as a reply"""
    url = f'https://discord.com/api/v9/channels/{channel_id}/messages'
    headers = get_headers(token)
    headers.pop('Content-Type', None)
    
    try:
        with open(file_path, 'rb') as f:
            files = {'file': f}
            payload = {}
            if reply_to:
                payload = {
                    'message_reference': {
                        'message_id': reply_to,
                        'channel_id': channel_id,
                        'fail_if_not_exists': False
                    }
                }
            
            response = session.post(url, headers=headers, files=files, data=payload)
            response.raise_for_status()
            
        if response.status_code == 200:
            print(f"Successfully sent {message_type}: {file_path}")
            return response.json().get('id')
        else:
            print(f"Failed to send {message_type}. Status: {response.status_code}")
            return None
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        return None
    except Exception as e:
        print(f"Error sending file: {str(e)}")
        return None

def send_sticker(session, token, channel_id, sticker_path, reply_to=None):
    """Send a sticker as a file"""
    # 对于贴纸，我们就直接作为普通文件发送
    return send_file_message(session, token, channel_id, sticker_path, "sticker", reply_to)

def add_reaction(session, token, channel_id, message_id):
    """Add a random emoji reaction to a message"""
    emoji = random.choice(EMOJI_LIST)
    url = f'https://discord.com/api/v9/channels/{channel_id}/messages/{message_id}/reactions/{emoji}/@me'
    headers = get_headers(token)
    
    try:
        response = session.put(url, headers=headers)
        response.raise_for_status()
        print(f"Successfully added reaction {emoji} to message {message_id}")
        return True
    except Exception as e:
        print(f"Failed to add reaction. Error: {str(e)}")
        return False

def get_recent_messages(session, token, channel_id, limit=50):
    """Get recent messages from the channel for replying/reacting"""
    url = f'https://discord.com/api/v9/channels/{channel_id}/messages?limit={limit}'
    headers = get_headers(token)
    
    try:
        response = session.get(url, headers=headers)
        response.raise_for_status()
        return [msg['id'] for msg in response.json()]
    except Exception as e:
        print(f"Failed to get recent messages. Error: {str(e)}")
        return []

def validate_token(session, token):
    """Validate Discord token"""
    url = 'https://discord.com/api/v9/users/@me'
    headers = get_headers(token)
    
    try:
        response = session.get(url, headers=headers, timeout=30)
        valid = response.status_code == 200
        if valid:
            print(f"[✓] Token {token[:20]}... 有效")
        else:
            print(f"[✗] Token {token[:20]}... 无效 (Status: {response.status_code})")
        return valid
    except Exception as e:
        print(f"[!] Token {token[:20]}... 验证出错: {str(e)}")
        return False

def process_message(session, token, msg, channel_id, recent_messages):
    """Process a single message with random action (send/reply/react)"""
    message_id, timestamp, msg_type, content, media_path = msg
    action_roll = random.random()
    
    # Use configurable probabilities
    if action_roll < REACTION_PROBABILITY and recent_messages:  # Reaction
        message_to_react = random.choice(recent_messages)
        return add_reaction(session, token, channel_id, message_to_react)
    
    reply_to = None
    if REACTION_PROBABILITY <= action_roll < (REACTION_PROBABILITY + REPLY_PROBABILITY) and recent_messages:  # Reply
        reply_to = random.choice(recent_messages)
    
    if msg_type == 'text':
        return send_text_message(session, token, channel_id, content, reply_to)
    elif msg_type == 'sticker':  # Handle stickers differently
        if media_path and media_path.strip():
            file_path = os.path.join('Hopper', media_path)
            return send_sticker(session, token, channel_id, file_path, reply_to)
    else:  # Other media types (images, videos)
        if media_path and media_path.strip():
            file_path = os.path.join('Hopper', media_path)
            return send_file_message(session, token, channel_id, file_path, msg_type, reply_to)
    return None

def main():
    # Create session with retry mechanism
    session = create_session()
    
    while True:  # Main loop
        # Validate tokens first
        valid_tokens = [token for token in tokens if validate_token(session, token)]
        if not valid_tokens:
            print("No valid tokens found!")
            return
        
        print(f"\n=== Starting new message cycle ===")
        print(f"Found {len(valid_tokens)} valid tokens")
        num_tokens = len(valid_tokens)
        
        # Read messages from CSV
        messages = []
        try:
            with open(CSV_FILE_PATH, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)  # Skip header
                messages = list(reader)
        except Exception as e:
            print(f"Error reading CSV file: {str(e)}")
            return
        
        # Reverse messages to send from bottom to top (oldest to newest)
        messages.reverse()
        
        # Group messages by the number of tokens
        message_groups = [messages[i:i + num_tokens] for i in range(0, len(messages), num_tokens)]
        
        print(f"Loaded {len(messages)} messages from CSV")
        print(f"Created {len(message_groups)} groups of {num_tokens} messages each")
        print(f"Message delay: {MIN_DELAY}-{MAX_DELAY} seconds")
        
        success_count = 0
        recent_messages = []  # Keep track of recent message IDs for replies/reactions
        
        # Process each group
        for group_idx, message_group in enumerate(message_groups, 1):
            print(f"\nProcessing group {group_idx}/{len(message_groups)}")
            
            # Randomly shuffle tokens for this group
            group_tokens = random.sample(valid_tokens, len(valid_tokens))
            
            # If the last group has fewer messages than tokens, only use needed tokens
            if len(message_group) < len(group_tokens):
                group_tokens = group_tokens[:len(message_group)]
            
            # Send messages in this group with shuffled tokens
            for msg, token in zip(message_group, group_tokens):
                try:
                    # Get recent messages for potential replies/reactions
                    if len(recent_messages) < 50:  # Only fetch if we don't have enough
                        new_messages = get_recent_messages(session, token, CHANNEL_ID)
                        recent_messages = (new_messages + recent_messages)[:50]  # Keep most recent 50
                    
                    # Process message with random action
                    result = process_message(session, token, msg, CHANNEL_ID, recent_messages)
                    
                    if result and isinstance(result, str):  # If it's a message ID
                        recent_messages.insert(0, result)  # Add to recent messages
                        success_count += 1
                    elif result is True:  # If it's a successful reaction
                        success_count += 1
                    
                    # Add configured random delay between messages
                    delay = random.uniform(MIN_DELAY, MAX_DELAY)
                    print(f"Waiting {delay:.1f} seconds before next message...")
                    time.sleep(delay)
                    
                except Exception as e:
                    print(f"Error processing message: {str(e)}")
                    continue
        
        print(f"\nMessage cycle complete!")
        print(f"Successfully sent {success_count} out of {len(messages)} messages")
        
        if not LOOP_ENABLED:
            break
        
        # Add random delay before next cycle
        loop_delay = random.uniform(LOOP_DELAY_MIN, LOOP_DELAY_MAX)
        print(f"\nWaiting {loop_delay:.1f} seconds before starting next cycle...")
        time.sleep(loop_delay)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScript stopped by user")
    except Exception as e:
        print(f"\nScript stopped due to error: {str(e)}")
