
import sqlite3

DATABASE_NAME = "chat_history.db"


# Connect to database
def get_connection():
    return sqlite3.connect(DATABASE_NAME)


# Create conversations table
def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


# Save a conversation
def save_conversation(chat_id, title):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO conversations (id, title)
        VALUES (?, ?)
    """, (chat_id, title))

    connection.commit()
    connection.close()


# Save a message
def save_message(chat_id, role, content):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO messages (conversation_id, role, content)
        VALUES (?, ?, ?)
    """, (chat_id, role, content))

    connection.commit()
    connection.close()


# Load all conversations
def load_conversations():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, title FROM conversations
        ORDER BY rowid ASC
    """)

    chats = cursor.fetchall()

    conversations = {}

    for chat_id, title in chats:

        cursor.execute("""
            SELECT role, content FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
        """, (chat_id,))

        messages = cursor.fetchall()

        conversations[chat_id] = {
            "title": title,
            "messages": [
                {
                    "role": role,
                    "content": content
                }
                for role, content in messages
            ]
        }

    connection.close()

    return conversations


# Delete all conversations
def delete_all_conversations():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM messages")
    cursor.execute("DELETE FROM conversations")

    connection.commit()
    connection.close()

