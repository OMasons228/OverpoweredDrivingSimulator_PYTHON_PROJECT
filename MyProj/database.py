import sqlite3

DB_PATH = "game_save.db"


class DatabaseManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS profile (
                id INTEGER PRIMARY KEY,
                coins INTEGER DEFAULT 50000,
                diamonds INTEGER DEFAULT 500,
                max_unlocked_level INTEGER DEFAULT 1,
                lvl_armor INTEGER DEFAULT 1,
                lvl_wheels INTEGER DEFAULT 1,
                lvl_engine INTEGER DEFAULT 1,
                lvl_weapon INTEGER DEFAULT 1,
                has_magnet INTEGER DEFAULT 0,
                has_front_ram INTEGER DEFAULT 0,
                has_rear_ram INTEGER DEFAULT 0
            )
        """)
        cursor.execute("SELECT COUNT(*) FROM profile")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO profile (id, coins, diamonds, max_unlocked_level, lvl_armor, lvl_wheels, lvl_engine, lvl_weapon, has_magnet, has_front_ram, has_rear_ram)
                VALUES (1, 50000, 500, 1, 1, 1, 1, 1, 0, 0, 0)
            """)
        conn.commit()
        conn.close()

    def load_profile(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT coins, diamonds, max_unlocked_level, lvl_armor, lvl_wheels, lvl_engine, lvl_weapon, has_magnet, has_front_ram, has_rear_ram FROM profile WHERE id=1")
        row = cursor.fetchone()
        conn.close()
        if row:
            return {
                "coins": row[0],
                "diamonds": row[1],
                "max_unlocked_level": row[2],
                "lvl_armor": row[3],
                "lvl_wheels": row[4],
                "lvl_engine": row[5],
                "lvl_weapon": row[6],
                "has_magnet": bool(row[7]),
                "has_front_ram": bool(row[8]),
                "has_rear_ram": bool(row[9])
            }
        return {}

    def save_profile(self, profile):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE profile SET
                coins = ?,
                diamonds = ?,
                max_unlocked_level = ?,
                lvl_armor = ?,
                lvl_wheels = ?,
                lvl_engine = ?,
                lvl_weapon = ?,
                has_magnet = ?,
                has_front_ram = ?,
                has_rear_ram = ?
            WHERE id = 1
        """, (
            profile["coins"],
            profile["diamonds"],
            profile["max_unlocked_level"],
            profile["lvl_armor"],
            profile["lvl_wheels"],
            profile["lvl_engine"],
            profile["lvl_weapon"],
            int(profile["has_magnet"]),
            int(profile["has_front_ram"]),
            int(profile["has_rear_ram"])
        ))
        conn.commit()
        conn.close()
