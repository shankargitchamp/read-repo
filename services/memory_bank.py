# services/memory_bank.py
import sqlite3
import json
from datetime import datetime
from typing import Optional

class MemoryBank:
    def __init__(self, dbpath: str = 'memory.db'):
        self.conn = sqlite3.connect(dbpath, check_same_thread=False)
        self._init()

    def _init(self):
        cur = self.conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, ts TEXT, type TEXT, payload TEXT)''')
        cur.execute('''CREATE TABLE IF NOT EXISTS kv(key TEXT PRIMARY KEY, value TEXT)''')
        self.conn.commit()

    def write_event(self, etype: str, payload: dict):
        cur = self.conn.cursor()
        cur.execute('INSERT INTO events(ts,type,payload) VALUES (?,?,?)', (datetime.utcnow().isoformat(), etype, json.dumps(payload)))
        self.conn.commit()

    def get_events(self, etype: Optional[str]=None, limit: int = 100):
        cur = self.conn.cursor()
        if etype:
            cur.execute('SELECT ts,type,payload FROM events WHERE type=? ORDER BY id DESC LIMIT ?', (etype, limit))
        else:
            cur.execute('SELECT ts,type,payload FROM events ORDER BY id DESC LIMIT ?', (limit,))
        rows = cur.fetchall()
        return [{'ts':r[0],'type':r[1],'payload':json.loads(r[2])} for r in rows]

    def put_kv(self, key: str, value: dict):
        cur = self.conn.cursor()
        cur.execute('INSERT OR REPLACE INTO kv(key,value) VALUES (?,?)', (key, json.dumps(value)))
        self.conn.commit()

    def get_kv(self, key: str):
        cur = self.conn.cursor()
        cur.execute('SELECT value FROM kv WHERE key=?', (key,))
        row = cur.fetchone()
        return json.loads(row[0]) if row else None
