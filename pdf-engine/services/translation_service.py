import sqlite3
from pathlib import Path

from google.cloud import translate_v2 as translate


# Persistent database location
DB_PATH = Path(__file__).resolve().parent / "translation_cache.db"


def initialize_cache():

    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS translations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_text TEXT NOT NULL,
            target_language TEXT NOT NULL,
            translated_text TEXT NOT NULL,
            UNIQUE(original_text, target_language)
        )
    """)

    connection.commit()
    connection.close()


def get_cached_translation(text, target_language):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT translated_text
        FROM translations
        WHERE original_text = ?
        AND target_language = ?
    """, (text, target_language))

    result = cursor.fetchone()

    connection.close()

    if result:
        return result[0]

    return None


def save_translation(text, target_language, translated_text):

    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        INSERT OR IGNORE INTO translations
        (original_text, target_language, translated_text)
        VALUES (?, ?, ?)
    """, (text, target_language, translated_text))

    connection.commit()
    connection.close()


def translate_text(text, target_language):

    if not text or not text.strip():
        return text

    # STEP 1: Check cache.
    cached_translation = get_cached_translation(
        text,
        target_language
    )

    if cached_translation is not None:
        print("CACHE HIT - Using saved translation")
        return cached_translation

    # STEP 2: Call Google only if translation isn't cached.
    print("CACHE MISS - Calling Google Translation API")

    client = translate.Client()

    result = client.translate(
        text,
        target_language=target_language
    )

    translated_text = result["translatedText"]

    # STEP 3: Save translation.
    save_translation(
        text,
        target_language,
        translated_text
    )

    return translated_text


# Initialize database when this module loads.
initialize_cache()