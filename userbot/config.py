import configparser
import os

# Create a default config file if it doesn't exist
if not os.path.exists('config.ini'):
    with open('config.ini', 'w') as f:
        f.write("""[telegram]
api_id =
api_hash =
session_name = userbot

[bot_settings]
target_bot_id =
autoguess_delay = 5
text_filter_regex = .*
similarity_threshold = 95
autoguess = on
target_bot_username =
database_path = userbot.db
""")

config = configparser.ConfigParser()
config.read('config.ini')

# Helper to safely get an integer from config
def get_int_or_none(section, key):
    value = config.get(section, key, fallback=None)
    if value and value.isdigit():
        return int(value)
    return None

# Telegram API credentials
API_ID = get_int_or_none('telegram', 'api_id')
API_HASH = config.get('telegram', 'api_hash')
SESSION_NAME = config.get('telegram', 'session_name', fallback='userbot')

# Bot settings
TARGET_BOT_ID = get_int_or_none('bot_settings', 'target_bot_id')
TARGET_BOT_USERNAME = config.get('bot_settings', 'target_bot_username', fallback=None)
AUTOGUESS_DELAY = config.getint('bot_settings', 'autoguess_delay', fallback=5)
TEXT_FILTER_REGEX = config.get('bot_settings', 'text_filter_regex', fallback='.*')
SIMILARITY_THRESHOLD = config.getint('bot_settings', 'similarity_threshold', fallback=95)
AUTOGUESS = config.getboolean('bot_settings', 'autoguess', fallback=True)
DATABASE_PATH = config.get('bot_settings', 'database_path', fallback='userbot.db')

def get_setting(section, key, fallback=None):
    """Gets a setting from the config file."""
    return config.get(section, key, fallback=fallback)

def set_setting(section, key, value):
    """Sets a setting in the config file."""
    if not config.has_section(section):
        config.add_section(section)
    config.set(section, key, str(value))
    with open('config.ini', 'w') as configfile:
        config.write(configfile)
    # Reload the config to reflect changes
    config.read('config.ini')