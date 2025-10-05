import sqlite3
from typing import List, Optional, Tuple

DB_NAME = "database.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                shortcode TEXT UNIQUE,
                fullname TEXT,
                group_name TEXT,
                matches_played INTEGER DEFAULT 0,
                wins INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                points INTEGER DEFAULT 0
            )""")
    conn.commit()
    conn.close()

def add_team(shortcode: str, fullname: str, group_name: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO teams (shortcode, fullname, group_name) VALUES (?, ?, ?)", 
              (shortcode, fullname, group_name))
    conn.commit()
    conn.close()

def register_win(shortcode: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE teams SET wins = wins + 1, matches_played = matches_played + 1, points = points + 2 WHERE shortcode = ?", (shortcode,))
    conn.commit()
    conn.close()

def register_loss(shortcode: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE teams SET losses = losses + 1, matches_played = matches_played + 1 WHERE shortcode = ?", (shortcode,))
    conn.commit()
    conn.close()

def get_standings(group: Optional[str] = None) -> List[sqlite3.Row]:
    conn = get_connection()
    c = conn.cursor()
    
    if group:
        c.execute("SELECT * FROM teams WHERE group_name = ? ORDER BY points DESC, wins DESC", (group,))
    else:
        c.execute("SELECT * FROM teams ORDER BY points DESC, wins DESC")
    
    teams = c.fetchall()
    conn.close()
    return teams

def get_team(shortcode: str) -> Optional[sqlite3.Row]:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM teams WHERE shortcode = ?", (shortcode,))
    team = c.fetchone()
    conn.close()
    return team

def get_all_groups() -> List[str]:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT DISTINCT group_name FROM teams ORDER BY group_name")
    groups = [row[0] for row in c.fetchall()]
    conn.close()
    return groups

def reset_database():
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM teams")
    conn.commit()
    conn.close()
