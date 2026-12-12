import sqlite3
from datetime import datetime

DB_NAME = "travels.db"

def init_db():
    """Создаёт таблицы, если их ещё нет."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS travels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        from_country TEXT NOT NULL,
        from_currency TEXT NOT NULL,
        to_country TEXT NOT NULL,
        to_currency TEXT NOT NULL,
        rate REAL NOT NULL,
        balance_home REAL NOT NULL,
        balance_foreign REAL NOT NULL,
        created_at TEXT NOT NULL,
        is_active INTEGER DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        travel_id INTEGER NOT NULL,
        amount_foreign REAL NOT NULL,
        amount_home REAL NOT NULL,
        description TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (travel_id) REFERENCES travels(id)
    )
    """)

    conn.commit()
    conn.close()

def create_travel(user_id, from_country, from_currency, to_country, to_currency, rate, balance_home, balance_foreign):
    """Создаёт новое путешествие."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO travels (user_id, from_country, from_currency, to_country, to_currency, rate, balance_home, balance_foreign, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, from_country, from_currency, to_country, to_currency, rate, balance_home, balance_foreign, datetime.now().isoformat()))
    conn.commit()
    travel_id = cur.lastrowid
    conn.close()
    return travel_id

def get_active_travel(user_id):
    """Возвращает активное путешествие пользователя."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM travels WHERE user_id = ? AND is_active = 1 ORDER BY id DESC LIMIT 1", (user_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return {
            "id": row[0], "user_id": row[1], "from_country": row[2], "from_currency": row[3],
            "to_country": row[4], "to_currency": row[5], "rate": row[6],
            "balance_home": row[7], "balance_foreign": row[8], "created_at": row[9]
        }
    return None

def update_balance(travel_id, balance_home, balance_foreign):
    """Обновляет баланс путешествия."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("UPDATE travels SET balance_home = ?, balance_foreign = ? WHERE id = ?", (balance_home, balance_foreign, travel_id))
    conn.commit()
    conn.close()

def update_rate(travel_id, new_rate):
    """Обновляет курс путешествия."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("UPDATE travels SET rate = ? WHERE id = ?", (new_rate, travel_id))
    conn.commit()
    conn.close()

def add_expense(travel_id, amount_foreign, amount_home, description=""):
    """Добавляет запись о расходе."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO expenses (travel_id, amount_foreign, amount_home, description, created_at)
    VALUES (?, ?, ?, ?, ?)
    """, (travel_id, amount_foreign, amount_home, description, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_history(travel_id, limit=10):
    """Возвращает историю расходов."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM expenses WHERE travel_id = ? ORDER BY id DESC LIMIT ?", (travel_id, limit))
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "travel_id": r[1], "amount_foreign": r[2], "amount_home": r[3], "description": r[4], "created_at": r[5]} for r in rows]

def deactivate_travel(travel_id):
    """Помечает путешествие как завершённое (сохраняет в истории)."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("UPDATE travels SET is_active = 0 WHERE id = ?", (travel_id,))
    conn.commit()
    conn.close()

def delete_travel(travel_id):
    """Удаляет путешествие и все его расходы."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE travel_id = ?", (travel_id,))
    cur.execute("DELETE FROM travels WHERE id = ?", (travel_id,))
    conn.commit()
    conn.close()

def get_all_travels(user_id):
    """Возвращает все путешествия пользователя (активные и завершённые)."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM travels WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return [{
        "id": r[0], "user_id": r[1], "from_country": r[2], "from_currency": r[3],
        "to_country": r[4], "to_currency": r[5], "rate": r[6],
        "balance_home": r[7], "balance_foreign": r[8], "created_at": r[9],
        "is_active": r[10]
    } for r in rows]

if __name__ == "__main__":
    init_db()
    print("✅ База данных инициализирована!")