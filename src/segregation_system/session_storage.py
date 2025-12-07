# session_storage.py

import os
import sqlite3


class SessionStorage:
    """
    Storage controller for Smart HVAC prepared sessions.
    Uses SQLite DB 'segregation.db' in the project root.
    """

    def __init__(self, db_path=None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        if db_path is None:
            db_path = os.path.join(base_dir, "segregation.db")

        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        conn = self._get_conn()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS prepared_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    meanGenPower REAL,
                    solarShare REAL,
                    deltaT_target REAL,
                    deltaT_out REAL,
                    numTargetTempChanges INTEGER,
                    timeOfDay REAL,
                    daySeason REAL,
                    label INTEGER
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    def store_prepared_session(self, session_dict):
        """
        session_dict must contain:
        meanGenPower, solarShare, deltaT_target, deltaT_out,
        numTargetTempChanges, timeOfDay, daySeason, label
        """
        conn = self._get_conn()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO prepared_sessions
                (meanGenPower, solarShare, deltaT_target, deltaT_out,
                 numTargetTempChanges, timeOfDay, daySeason, label)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_dict["meanGenPower"],
                    session_dict["solarShare"],
                    session_dict["deltaT_target"],
                    session_dict["deltaT_out"],
                    session_dict["numTargetTempChanges"],
                    session_dict["timeOfDay"],
                    session_dict["daySeason"],
                    session_dict["label"],
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def load_all_sessions(self):
        conn = self._get_conn()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT meanGenPower, solarShare, deltaT_target, deltaT_out,
                       numTargetTempChanges, timeOfDay, daySeason, label
                FROM prepared_sessions
                """
            )
            rows = cur.fetchall()
        finally:
            conn.close()

        sessions = []
        for row in rows:
            sessions.append(
                {
                    "meanGenPower": row[0],
                    "solarShare": row[1],
                    "deltaT_target": row[2],
                    "deltaT_out": row[3],
                    "numTargetTempChanges": row[4],
                    "timeOfDay": row[5],
                    "daySeason": row[6],
                    "label": row[7],
                }
            )
        return sessions

    def remove_all_sessions(self):
        conn = self._get_conn()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM prepared_sessions")
            conn.commit()
        finally:
            conn.close()
