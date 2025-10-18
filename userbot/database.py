import aiosqlite
from .config import DATABASE_PATH

async def initialize_database():
    """Initializes the database and creates tables if they don't exist."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS characters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id TEXT NOT NULL,
                p_hash TEXT NOT NULL,
                caption TEXT,
                sender_id INTEGER,
                message_id INTEGER,
                date TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS photo_filters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                p_hash TEXT NOT NULL UNIQUE
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        await db.commit()

async def add_character(file_id, p_hash, caption, sender_id, message_id, date):
    """Adds a new character to the database."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT INTO characters (file_id, p_hash, caption, sender_id, message_id, date) VALUES (?, ?, ?, ?, ?, ?)",
            (file_id, p_hash, caption, sender_id, message_id, date)
        )
        await db.commit()

async def add_photo_filter(p_hash):
    """Adds a new photo filter to the database."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        try:
            await db.execute("INSERT INTO photo_filters (p_hash) VALUES (?)", (p_hash,))
            await db.commit()
            return True
        except aiosqlite.IntegrityError:
            return False  # p_hash already exists

async def get_photo_filters():
    """Retrieves all photo filters from the database."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT p_hash FROM photo_filters")
        rows = await cursor.fetchall()
        return [row[0] for row in rows]

async def list_saved_characters():
    """Lists all saved characters from the database."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT id, file_id, p_hash, caption FROM characters ORDER BY date DESC")
        return await cursor.fetchall()

async def get_setting(key, default=None):
    """Gets a setting from the database."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = await cursor.fetchone()
        return row[0] if row else default

async def set_setting(key, value):
    """Sets a setting in the database."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
        await db.commit()