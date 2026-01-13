from __future__ import annotations
import json
from dataclasses import dataclass
from typing import Any

import psycopg

@dataclass
class SqlAdapter:
    dsn: str

    def _conn(self):
        return psycopg.connect(self.dsn)

    def demo(self):
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id, name FROM homes ORDER BY created_at DESC LIMIT 1;")
                home_id, home_name = cur.fetchone()
                print(f"[SQL] Home: {home_name} ({home_id})")

                cur.execute("""
                    SELECT d.id, d.name, d.serial, d.type, d.state
                    FROM devices d
                    JOIN rooms r ON r.id=d.room_id
                    WHERE r.home_id=%s
                    ORDER BY d.created_at
                    LIMIT 5;
                """, (home_id,))
                devices = cur.fetchall()
                for did, name, serial, dtype, state in devices:
                    print(f"  device={name} serial={serial} type={dtype} state={state}")

                # имитация события: датчик движения -> лог
                cur.execute("SELECT id FROM devices WHERE serial='SENS-001' LIMIT 1;")
                sens_id = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO event_logs(home_id, device_id, event_type, payload) VALUES (%s,%s,%s,%s)",
                    (home_id, sens_id, "motion", json.dumps({"motion": True}))
                )
                conn.commit()
                print("[SQL] logged event motion")

                cur.execute("""
                    SELECT event_type, payload, created_at
                    FROM event_logs
                    WHERE home_id=%s
                    ORDER BY created_at DESC
                    LIMIT 3;
                """, (home_id,))
                for et, payload, ts in cur.fetchall():
                    print(f"  event={et} at={ts} payload={payload}")

