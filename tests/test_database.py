import pytest
import pytest_asyncio
import asyncio
import os
import sys

# Add project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from userbot import database

# Use a test-specific database
TEST_DB_PATH = 'test_userbot.db'

@pytest.fixture(scope="module")
def event_loop():
    """Create an instance of the default event loop for each test module."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="module")
def event_loop():
    loop = asyncio.get_event_loop()
    yield loop
    loop.close()

@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """Fixture to set up and tear down the database for each test."""
    database.DATABASE_PATH = TEST_DB_PATH
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)
    await database.initialize_database()
    yield
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)

@pytest.mark.asyncio
async def test_add_and_list_character():
    """Test adding a character and listing characters."""
    await database.add_character('file123', 'p_hash_abc', 'caption test', 12345, 67890, '2023-10-27T10:00:00')
    characters = await database.list_saved_characters()
    assert len(characters) == 1
    assert characters[0][1] == 'file123'
    assert characters[0][2] == 'p_hash_abc'
    assert characters[0][3] == 'caption test'

@pytest.mark.asyncio
async def test_add_and_get_photo_filter():
    """Test adding and retrieving photo filters."""
    assert await database.add_photo_filter('p_hash_filter_1') is True
    # Test adding a duplicate
    assert await database.add_photo_filter('p_hash_filter_1') is False
    filters = await database.get_photo_filters()
    assert len(filters) == 1
    assert filters[0] == 'p_hash_filter_1'

@pytest.mark.asyncio
async def test_settings():
    """Test setting and getting a setting."""
    await database.set_setting('test_key', 'test_value')
    value = await database.get_setting('test_key')
    assert value == 'test_value'

    # Test getting a non-existent key with a default
    value = await database.get_setting('non_existent_key', 'default')
    assert value == 'default'

    # Test overwriting a setting
    await database.set_setting('test_key', 'new_value')
    value = await database.get_setting('test_key')
    assert value == 'new_value'