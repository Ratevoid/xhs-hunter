"""SQLite数据库管理"""
import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Any
from .models import Account, Note, Topic, Content, DataRecord


SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    nickname TEXT,
    followers INTEGER DEFAULT 0,
    following INTEGER DEFAULT 0,
    likes INTEGER DEFAULT 0,
    notes_count INTEGER DEFAULT 0,
    category TEXT,
    bio TEXT,
    avatar_url TEXT,
    homepage_url TEXT,
    monetization_type TEXT,
    avg_likes REAL DEFAULT 0,
    avg_comments REAL DEFAULT 0,
    avg_collects REAL DEFAULT 0,
    engagement_rate REAL DEFAULT 0,
    notes_json TEXT DEFAULT '[]',
    tags_json TEXT DEFAULT '[]',
    created_at TEXT,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER,
    title TEXT,
    content TEXT,
    note_type TEXT DEFAULT 'image',
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    collects INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    topic_tags_json TEXT DEFAULT '[]',
    publish_time TEXT,
    note_url TEXT,
    cover_url TEXT,
    is_hot INTEGER DEFAULT 0,
    created_at TEXT,
    FOREIGN KEY (account_id) REFERENCES accounts(id)
);

CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    category TEXT,
    formula_type TEXT,
    keywords_json TEXT DEFAULT '[]',
    target_audience TEXT,
    pain_point TEXT,
    solution TEXT,
    reference_notes_json TEXT DEFAULT '[]',
    potential_score REAL DEFAULT 0,
    status TEXT DEFAULT 'pending',
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS contents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id INTEGER,
    title TEXT,
    body TEXT,
    tags_json TEXT DEFAULT '[]',
    cover_prompt TEXT,
    cover_path TEXT,
    images_json TEXT DEFAULT '[]',
    status TEXT DEFAULT 'draft',
    publish_time TEXT,
    platform_data_json TEXT DEFAULT '{}',
    created_at TEXT,
    updated_at TEXT,
    FOREIGN KEY (topic_id) REFERENCES topics(id)
);

CREATE TABLE IF NOT EXISTS data_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content_id INTEGER,
    date TEXT,
    views INTEGER DEFAULT 0,
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    collects INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    followers_gained INTEGER DEFAULT 0,
    revenue REAL DEFAULT 0,
    notes TEXT,
    created_at TEXT,
    FOREIGN KEY (content_id) REFERENCES contents(id)
);

CREATE INDEX IF NOT EXISTS idx_accounts_category ON accounts(category);
CREATE INDEX IF NOT EXISTS idx_accounts_followers ON accounts(followers);
CREATE INDEX IF NOT EXISTS idx_notes_account_id ON notes(account_id);
CREATE INDEX IF NOT EXISTS idx_notes_is_hot ON notes(is_hot);
CREATE INDEX IF NOT EXISTS idx_topics_status ON topics(status);
CREATE INDEX IF NOT EXISTS idx_contents_status ON contents(status);
CREATE INDEX IF NOT EXISTS idx_data_records_content_id ON data_records(content_id);
CREATE INDEX IF NOT EXISTS idx_data_records_date ON data_records(date);
"""


class Database:
    """数据库管理器"""

    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = str(Path.cwd() / "xhs-hunter.db")
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self):
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self):
        self.conn.close()

    def _row_to_dict(self, row: sqlite3.Row) -> Dict:
        d = dict(row)
        # 解析JSON字段
        json_fields = ["notes_json", "tags_json", "topic_tags_json",
                       "keywords_json", "reference_notes_json",
                       "images_json", "platform_data_json"]
        for f in json_fields:
            if f in d and d[f]:
                try:
                    d[f.replace("_json", "")] = json.loads(d[f])
                except (json.JSONDecodeError, TypeError):
                    d[f.replace("_json", "")] = []
                del d[f]
        return d

    # ============ Account CRUD ============

    def add_account(self, account: Account) -> int:
        now = datetime.now().isoformat()
        cursor = self.conn.execute("""
            INSERT OR REPLACE INTO accounts
            (username, nickname, followers, following, likes, notes_count,
             category, bio, avatar_url, homepage_url, monetization_type,
             avg_likes, avg_comments, avg_collects, engagement_rate,
             notes_json, tags_json, created_at, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            account.username, account.nickname, account.followers,
            account.following, account.likes, account.notes_count,
            account.category, account.bio, account.avatar_url,
            account.homepage_url, account.monetization_type,
            account.avg_likes, account.avg_comments, account.avg_collects,
            account.engagement_rate,
            json.dumps(account.notes, ensure_ascii=False),
            json.dumps(account.tags, ensure_ascii=False),
            now, now
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_account(self, account_id: int) -> Optional[Dict]:
        row = self.conn.execute("SELECT * FROM accounts WHERE id=?", (account_id,)).fetchone()
        return self._row_to_dict(row) if row else None

    def get_account_by_username(self, username: str) -> Optional[Dict]:
        row = self.conn.execute("SELECT * FROM accounts WHERE username=?", (username,)).fetchone()
        return self._row_to_dict(row) if row else None

    def list_accounts(self, category: str = None, min_followers: int = 0,
                      limit: int = 100) -> List[Dict]:
        query = "SELECT * FROM accounts WHERE followers >= ?"
        params = [min_followers]
        if category:
            query += " AND category = ?"
            params.append(category)
        query += " ORDER BY followers DESC LIMIT ?"
        params.append(limit)
        rows = self.conn.execute(query, params).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def delete_account(self, account_id: int):
        self.conn.execute("DELETE FROM accounts WHERE id=?", (account_id,))
        self.conn.execute("DELETE FROM notes WHERE account_id=?", (account_id,))
        self.conn.commit()

    # ============ Note CRUD ============

    def add_note(self, note: Note) -> int:
        now = datetime.now().isoformat()
        cursor = self.conn.execute("""
            INSERT INTO notes
            (account_id, title, content, note_type, likes, comments, collects,
             shares, topic_tags_json, publish_time, note_url, cover_url, is_hot, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            note.account_id, note.title, note.content, note.note_type,
            note.likes, note.comments, note.collects, note.shares,
            json.dumps(note.topic_tags, ensure_ascii=False),
            note.publish_time, note.note_url, note.cover_url,
            1 if note.is_hot else 0, now
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_hot_notes(self, account_id: int = None, limit: int = 20) -> List[Dict]:
        query = "SELECT * FROM notes WHERE is_hot = 1"
        params = []
        if account_id:
            query += " AND account_id = ?"
            params.append(account_id)
        query += " ORDER BY likes DESC LIMIT ?"
        params.append(limit)
        rows = self.conn.execute(query, params).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def list_notes(self, account_id: int = None, limit: int = 100) -> List[Dict]:
        query = "SELECT * FROM notes"
        params = []
        if account_id:
            query += " WHERE account_id = ?"
            params.append(account_id)
        query += " ORDER BY likes DESC LIMIT ?"
        params.append(limit)
        rows = self.conn.execute(query, params).fetchall()
        return [self._row_to_dict(r) for r in rows]

    # ============ Topic CRUD ============

    def add_topic(self, topic: Topic) -> int:
        now = datetime.now().isoformat()
        cursor = self.conn.execute("""
            INSERT INTO topics
            (title, category, formula_type, keywords_json, target_audience,
             pain_point, solution, reference_notes_json, potential_score, status, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (
            topic.title, topic.category, topic.formula_type,
            json.dumps(topic.keywords, ensure_ascii=False),
            topic.target_audience, topic.pain_point, topic.solution,
            json.dumps(topic.reference_notes, ensure_ascii=False),
            topic.potential_score, topic.status, now
        ))
        self.conn.commit()
        return cursor.lastrowid

    def list_topics(self, status: str = None, category: str = None,
                    limit: int = 100) -> List[Dict]:
        query = "SELECT * FROM topics WHERE 1=1"
        params = []
        if status:
            query += " AND status = ?"
            params.append(status)
        if category:
            query += " AND category = ?"
            params.append(category)
        query += " ORDER BY potential_score DESC LIMIT ?"
        params.append(limit)
        rows = self.conn.execute(query, params).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def update_topic_status(self, topic_id: int, status: str):
        self.conn.execute("UPDATE topics SET status=? WHERE id=?", (status, topic_id))
        self.conn.commit()

    # ============ Content CRUD ============

    def add_content(self, content: Content) -> int:
        now = datetime.now().isoformat()
        cursor = self.conn.execute("""
            INSERT INTO contents
            (topic_id, title, body, tags_json, cover_prompt, cover_path,
             images_json, status, publish_time, platform_data_json, created_at, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            content.topic_id, content.title, content.body,
            json.dumps(content.tags, ensure_ascii=False),
            content.cover_prompt, content.cover_path,
            json.dumps(content.images, ensure_ascii=False),
            content.status, content.publish_time,
            json.dumps(content.platform_data, ensure_ascii=False),
            now, now
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_content(self, content_id: int) -> Optional[Dict]:
        row = self.conn.execute("SELECT * FROM contents WHERE id=?", (content_id,)).fetchone()
        return self._row_to_dict(row) if row else None

    def list_contents(self, status: str = None, limit: int = 100) -> List[Dict]:
        query = "SELECT * FROM contents"
        params = []
        if status:
            query += " WHERE status = ?"
            params.append(status)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        rows = self.conn.execute(query, params).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def update_content_status(self, content_id: int, status: str):
        now = datetime.now().isoformat()
        self.conn.execute("UPDATE contents SET status=?, updated_at=? WHERE id=?",
                          (status, now, content_id))
        self.conn.commit()

    def update_content_platform_data(self, content_id: int, data: Dict):
        now = datetime.now().isoformat()
        self.conn.execute("UPDATE contents SET platform_data_json=?, updated_at=? WHERE id=?",
                          (json.dumps(data, ensure_ascii=False), now, content_id))
        self.conn.commit()

    # ============ DataRecord CRUD ============

    def add_data_record(self, record: DataRecord) -> int:
        now = datetime.now().isoformat()
        cursor = self.conn.execute("""
            INSERT INTO data_records
            (content_id, date, views, likes, comments, collects, shares,
             followers_gained, revenue, notes, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (
            record.content_id, record.date, record.views, record.likes,
            record.comments, record.collects, record.shares,
            record.followers_gained, record.revenue, record.notes, now
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_data_records(self, content_id: int = None, start_date: str = None,
                         end_date: str = None, limit: int = 365) -> List[Dict]:
        query = "SELECT * FROM data_records WHERE 1=1"
        params = []
        if content_id:
            query += " AND content_id = ?"
            params.append(content_id)
        if start_date:
            query += " AND date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND date <= ?"
            params.append(end_date)
        query += " ORDER BY date DESC LIMIT ?"
        params.append(limit)
        rows = self.conn.execute(query, params).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def get_daily_summary(self, date: str = None) -> Dict:
        """获取某日数据汇总"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        row = self.conn.execute("""
            SELECT
                COUNT(DISTINCT content_id) as posts_count,
                SUM(views) as total_views,
                SUM(likes) as total_likes,
                SUM(comments) as total_comments,
                SUM(collects) as total_collects,
                SUM(followers_gained) as total_followers,
                SUM(revenue) as total_revenue
            FROM data_records WHERE date = ?
        """, (date,)).fetchone()
        return dict(row) if row else {}
