from __future__ import annotations
import os
import requests
from dataclasses import dataclass

@dataclass
class Back4appAdapter:
    server_url: str
    app_id: str
    rest_key: str
    username: str
    password: str

    def _headers(self, session_token: str | None = None):
        h = {
            "X-Parse-Application-Id": self.app_id,
            "X-Parse-REST-API-Key": self.rest_key,
            "Content-Type": "application/json",
        }
        if session_token:
            h["X-Parse-Session-Token"] = session_token
        return h

    def login(self) -> str:
        r = requests.get(
            f"{self.server_url}/login",
            headers=self._headers(),
            params={"username": self.username, "password": self.password},
            timeout=30,
        )
        r.raise_for_status()
        return r.json()["sessionToken"]

    def cloud_call(self, fn: str, params: dict, session_token: str):
        r = requests.post(
            f"{self.server_url}/functions/{fn}",
            headers=self._headers(session_token),
            json=params,
            timeout=30,
        )
        r.raise_for_status()
        return r.json().get("result")

    def demo(self):
        token = self.login()
        print("[Back4app] logged in")

        # Для demo ожидается, что в Back4app уже создан Home и вы знаете homeId.
        # В курсовом удобно сохранить homeId в переменной окружения.
        home_id = os.getenv("PARSE_HOME_ID")
        if not home_id:
            raise SystemExit("Укажите PARSE_HOME_ID (id дома) в переменных окружения для demo")

        res = self.cloud_call("getRecentEvents", {"homeId": home_id, "limit": 3}, token)
        if not res:
            print("[Back4app] no events yet")
        else:
            for ev in res:
                print(f"  event={ev.get('eventType')} at={ev.get('createdAt')} payload={ev.get('payload')}")

