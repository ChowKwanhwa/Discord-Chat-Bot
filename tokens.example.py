# Discord bot tokens - Replace these with your actual tokens
tokens = [
    "YOUR_DISCORD_TOKEN_1",
    "YOUR_DISCORD_TOKEN_2",
    "YOUR_DISCORD_TOKEN_3"
]

# Discord channel ID where messages will be sent
CHANNEL_ID = "YOUR_CHANNEL_ID"

# Message sending configuration
MIN_DELAY = 2  # Minimum delay between messages in seconds
MAX_DELAY = 60  # Maximum delay between messages in seconds

# Loop configuration
LOOP_ENABLED = True  # Set to True to run the script continuously
LOOP_DELAY_MIN = 300  # Minimum delay between loops in seconds (5 minutes)
LOOP_DELAY_MAX = 600  # Maximum delay between loops in seconds (10 minutes)

# Message behavior probabilities (must sum to 1.0 or less)
REACTION_PROBABILITY = 0.15  # 15% chance to only add reaction without sending message
REPLY_PROBABILITY = 0.25     # 25% chance to reply to an existing message
# Remaining probability (60%) will be normal messages

# CSV file path configuration
CSV_FILE_PATH = 'Hopper/Hopper_messages.csv'  # Path to the CSV file containing messages


## https://discord.com/channels/1428276387319517184/1428276387919298622
