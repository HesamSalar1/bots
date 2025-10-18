import asyncio
import logging
from telethon import TelegramClient, events
from telethon.tl.types import MessageMediaPhoto
from PIL import Image
import imagehash
import io
import re

from . import config
from . import database

# Configure logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize the client
client = TelegramClient(config.SESSION_NAME, config.API_ID, config.API_HASH)

# In-memory state
autoguess_enabled = config.AUTOGUESS
scheduler = None

async def calculate_phash(photo):
    """Calculates the perceptual hash of a photo."""
    image_bytes = await client.download_media(photo, file=bytes)
    image = Image.open(io.BytesIO(image_bytes))
    return imagehash.phash(image)

async def is_similar_image(p_hash, threshold):
    """Checks if an image is similar to any of the filtered images."""
    filtered_hashes = await database.get_photo_filters()
    if not filtered_hashes:
        return False
    for filtered_hash_str in filtered_hashes:
        filtered_hash = imagehash.hex_to_hash(filtered_hash_str)
        if 1 - (p_hash - filtered_hash) / len(p_hash.hash) ** 2 >= threshold / 100.0:
            return True
    return False

@client.on(events.NewMessage)
async def message_handler(event):
    """Handles incoming messages."""
    message = event.message

    # Ensure the message object and its sender attribute are not None
    if not message or not message.sender:
        return

    # 1. Filter: Must be a reply
    if not message.is_reply:
        return

    # 2. Filter: Must contain a photo
    if not message.photo:
        return

    # 3. Filter: Must be from the target bot (if specified)
    target_bot_id = await database.get_setting('target_bot_id', config.TARGET_BOT_ID)
    if target_bot_id and message.sender_id != int(target_bot_id):
        return

    # 4. Filter: Caption must match regex
    text_filter_regex = await database.get_setting('text_filter_regex', config.TEXT_FILTER_REGEX)
    if not re.match(text_filter_regex, message.caption or ""):
        return

    # 5. Filter: Image similarity
    p_hash = await calculate_phash(message.photo)
    similarity_threshold = await database.get_setting('similarity_threshold', config.SIMILARITY_THRESHOLD)
    if await is_similar_image(p_hash, float(similarity_threshold)):
        logger.info(f"Filtered out image with pHash {p_hash} due to similarity.")
        return

    # Save the character
    await database.add_character(
        file_id=message.photo.id,
        p_hash=str(p_hash),
        caption=message.caption,
        sender_id=message.sender_id,
        message_id=message.id,
        date=message.date.isoformat()
    )
    logger.info(f"Saved new character with message ID {message.id}")

    # Trigger auto-guess if enabled
    if autoguess_enabled:
        delay = await database.get_setting('autoguess_delay', config.AUTOGUESS_DELAY)
        asyncio.create_task(schedule_guess(event.chat_id, message.id, int(delay)))


async def schedule_guess(chat_id, message_id, delay):
    """Schedules a 'guess' action."""
    await asyncio.sleep(delay)
    try:
        # This is a placeholder for the "guess" action.
        # You would replace this with the actual command, e.g., /guess
        await client.send_message(chat_id, "Guessing...", reply_to=message_id)
        logger.info(f"Sent guess for message ID {message_id}")
    except Exception as e:
        logger.error(f"Failed to send guess for message ID {message_id}: {e}")


# Command to toggle autoguess
@client.on(events.NewMessage(from_users='me', pattern='/autoguess'))
async def toggle_autoguess(event):
    global autoguess_enabled
    parts = event.raw_text.split()
    if len(parts) > 1 and parts[1].lower() in ['on', 'off']:
        autoguess_enabled = (parts[1].lower() == 'on')
        await database.set_setting('autoguess', autoguess_enabled)
        await event.edit(f"Autoguess is now {'ON' if autoguess_enabled else 'OFF'}.")
    else:
        await event.edit(f"Autoguess is currently {'ON' if autoguess_enabled else 'OFF'}. Use `/autoguess on/off` to change.")

# Command to set delay
@client.on(events.NewMessage(from_users='me', pattern='/delay'))
async def set_delay(event):
    parts = event.raw_text.split()
    if len(parts) > 1 and parts[1].isdigit():
        delay = int(parts[1])
        await database.set_setting('autoguess_delay', delay)
        await event.edit(f"Autoguess delay set to {delay} seconds.")
    else:
        current_delay = await database.get_setting('autoguess_delay', config.AUTOGUESS_DELAY)
        await event.edit(f"Current delay is {current_delay}s. Use `/delay <seconds>` to set a new delay.")

# Command to set target bot
@client.on(events.NewMessage(from_users='me', pattern='/set_target_bot'))
async def set_target_bot(event):
    parts = event.raw_text.split()
    if len(parts) > 1:
        bot_username = parts[1].lstrip('@')
        try:
            entity = await client.get_entity(bot_username)
            await database.set_setting('target_bot_id', entity.id)
            await database.set_setting('target_bot_username', bot_username)
            await event.edit(f"Target bot set to @{bot_username} (ID: {entity.id}).")
        except Exception as e:
            await event.edit(f"Could not find bot @{bot_username}. Error: {e}")
    else:
        target_bot_username = await database.get_setting('target_bot_username', 'Not Set')
        await event.edit(f"Current target bot: {target_bot_username}. Use `/set_target_bot <username>`.")

# Command to add a photo filter
@client.on(events.NewMessage(from_users='me', pattern='/add_filter'))
async def add_filter_command(event):
    if not event.is_reply:
        await event.edit("Please reply to a message with a photo to add its hash to the filter list.")
        return

    reply_message = await event.get_reply_message()
    if not reply_message.photo:
        await event.edit("The replied message must contain a photo.")
        return

    p_hash = await calculate_phash(reply_message.photo)
    if await database.add_photo_filter(str(p_hash)):
        await event.edit(f"Added photo with pHash `{p_hash}` to filters.")
    else:
        await event.edit(f"Photo with pHash `{p_hash}` is already in the filter list.")

# Command to list saved characters
@client.on(events.NewMessage(from_users='me', pattern='/list_saved'))
async def list_saved_command(event):
    characters = await database.list_saved_characters()
    if not characters:
        await event.edit("No characters saved yet.")
        return

    response = "Saved Characters:\n\n"
    for char in characters[:10]: # Limit to 10 to avoid message length issues
        response += f"ID: {char[0]}, pHash: `{char[2]}`, Caption: `{char[3]}`\n"

    await event.edit(response)


async def main():
    """Main function to start the userbot."""
    global autoguess_enabled
    await database.initialize_database()

    # Load settings from DB, falling back to config
    autoguess_enabled = await database.get_setting('autoguess', str(config.AUTOGUESS))
    autoguess_enabled = (autoguess_enabled.lower() == 'true')

    if await database.get_setting('target_bot_id') is None and config.TARGET_BOT_ID:
        await database.set_setting('target_bot_id', config.TARGET_BOT_ID)
    if await database.get_setting('autoguess_delay') is None:
        await database.set_setting('autoguess_delay', config.AUTOGUESS_DELAY)
    if await database.get_setting('text_filter_regex') is None:
        await database.set_setting('text_filter_regex', config.TEXT_FILTER_REGEX)
    if await database.get_setting('similarity_threshold') is None:
        await database.set_setting('similarity_threshold', config.SIMILARITY_THRESHOLD)

    await client.start()
    logger.info("Userbot started...")
    me = await client.get_me()
    logger.info(f"Logged in as {me.first_name} (ID: {me.id})")
    await client.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())