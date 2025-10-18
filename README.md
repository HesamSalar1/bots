# Telegram Userbot for Automated Guessing

This userbot is designed to automate interactions within Telegram groups. It listens for messages that are replies, contain photos, and come from a specific bot. When a message matches these criteria, the userbot saves the character's information (image, caption, and metadata) to a local SQLite database and, after a configurable delay, performs an automatic "guess" action.

## Features

- **Message Listening:** Monitors messages in all groups the user is a part of.
- **Advanced Filtering:**
  - **Reply-Only:** Only processes messages that are replies.
  - **Photo-Only:** Only processes messages that contain a photo.
  - **Sender-Specific:** Can be configured to only listen to a specific bot's messages.
  - **Text-Based:** Filters message captions using a regular expression.
  - **Image-Based:** Filters out images that are too similar to a predefined set of images using perceptual hashing (pHash).
- **Data Persistence:** Saves character data, including the image's `file_id` and perceptual hash, to an SQLite database.
- **Automated Actions:** Performs a "guess" action (e.g., sending a `/guess` command) after a configurable delay.
- **Runtime Configuration:** Bot settings can be adjusted on-the-fly with commands.
- **Activation Toggle:** The auto-guessing functionality can be turned on or off.

## Setup

1.  **Prerequisites:**
    -   Python 3.10+
    -   A Telegram account with API credentials (`api_id` and `api_hash`). You can get these from [my.telegram.org](https://my.telegram.org).

2.  **Clone the Repository:**
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure the Userbot:**
    -   Find the `config.ini.example` file and rename it to `config.ini`.
    -   Open `config.ini` and fill in your details:
        -   `api_id`: Your Telegram API ID.
        -   `api_hash`: Your Telegram API hash.
        -   `target_bot_username`: (Optional) The username of the bot you want to listen to (e.g., `SomeBotUsername`).

5.  **Run the Userbot:**
    ```bash
    python -m userbot.main
    ```
    The first time you run it, you may be prompted to enter your phone number, a code sent to you on Telegram, and your two-factor authentication password if you have one set up. A `.session` file will be created to keep you logged in.

## Commands

You can control the userbot by sending messages to yourself (e.g., in your "Saved Messages") or in any chat.

-   `/autoguess [on/off]` - Toggle the autoguess feature.
    -   Example: `/autoguess on`
-   `/delay [seconds]` - Set the delay for the autoguess action.
    -   Example: `/delay 10`
-   `/set_target_bot [bot_username]` - Set the target bot to listen to.
    -   Example: `/set_target_bot @SomeOtherBot`
-   `/add_filter` - Reply to a message with a photo to add its perceptual hash to the filter list. This will prevent the bot from saving similar images.
-   `/list_saved` - List the 10 most recently saved characters.

## How It Works

-   **Perceptual Hashing (pHash):** When a new image is detected, the userbot calculates its pHash. This hash is compared against a list of "filtered" hashes. If the new image is too similar to a filtered one, it's ignored. This is useful for filtering out common images like "level up" notifications or banners.
-   **Async Scheduling:** The bot uses `asyncio` to handle delayed actions without blocking other operations, ensuring that it can process multiple messages concurrently.
-   **SQLite Database:** All data is stored locally in a `userbot.db` file, making the bot self-contained and easy to manage.

## Testing

To run the unit tests for the database module, use `pytest`:
```bash
pytest
```