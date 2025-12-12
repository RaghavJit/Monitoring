# db.py
import sqlite3
import os
import re 

DB_PATH = "sites.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sites (
            name TEXT NOT NULL CHECK(name <> ''),
            url TEXT PRIMARY KEY,
            status TEXT,
            last_seen TEXT,
            report_sent TEXT,
            error_message TEXT
        );
    """)
    conn.commit()
    conn.close()

def add_site(name, url):
    url = url.strip()
    name = name.strip()
    pattern = re.compile(r'^(https?://[a-zA-Z0-9.-]+\.(com|in|org|net|edu|gov|io|co|info|app)(/.*)?)$')

    if not pattern.match(url):
        raise ValueError(f"Invalid URL: {url}. Must start with http:// or https:// and end with a valid domain.")

    if name == "":
        raise ValueError(f"Invalid Name: {name}. Must not be empty.")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR IGNORE INTO sites (name, url, status, last_seen, report_sent)
        VALUES (?, ?, 'UNKNOWN', NULL, NULL);
    """, (name, url,))
    conn.commit()
    conn.close()

def delete_site_from_db(url):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM sites WHERE url = ?;", (url,))
    conn.commit()
    conn.close()

def get_all_sites():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT name, url, status, last_seen, report_sent, error_message FROM sites;")
    rows = cur.fetchall()
    conn.close()
    return rows

def update_site_status_and_lastseen(url, status, last_seen, error):
    """Update status and last_seen of a site"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE sites
        SET status = ?, error_message = ?, last_seen = ?
        WHERE url = ?;
    """, (status, error, last_seen, url))
    conn.commit()
    conn.close()

def update_last_reported(url, report_sent):
    """Update report_sent timestamp after sending alert"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE sites SET report_sent = ? WHERE url = ?", (report_sent, url))
    conn.commit()
    conn.close()

if not os.path.exists(DB_PATH):
    init_db()
