from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Добавляем путь к адаптерам
sys.path.insert(0, str(Path(__file__).parent.parent / "console_app"))

from adapters.sql_adapter import SqlAdapter
from adapters.back4app_adapter import Back4appAdapter

load_dotenv()

app = FastAPI(title="SQL vs BaaS Comparison Demo")

# Определяем путь к шаблонам относительно текущего файла
base_dir = Path(__file__).parent
templates = Jinja2Templates(directory=str(base_dir / "templates"))
app.mount("/static", StaticFiles(directory=str(base_dir / "static")), name="static")

def get_sql_adapter():
    dsn = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5433/smarthome")
    return SqlAdapter(dsn=dsn)

def get_back4app_adapter():
    return Back4appAdapter(
        server_url=os.getenv("PARSE_SERVER_URL", "https://parseapi.back4app.com"),
        app_id=os.environ.get("PARSE_APP_ID", ""),
        rest_key=os.environ.get("PARSE_REST_KEY", ""),
        username=os.environ.get("PARSE_USERNAME", ""),
        password=os.environ.get("PARSE_PASSWORD", ""),
    )

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/demo/sql", response_class=HTMLResponse)
def demo_sql(request: Request, adapter: SqlAdapter = Depends(get_sql_adapter)):
    try:
        with adapter._conn() as conn:
            with conn.cursor() as cur:
                # Получаем последний дом
                cur.execute("SELECT id, name FROM homes ORDER BY created_at DESC LIMIT 1;")
                home_row = cur.fetchone()
                if not home_row:
                    return templates.TemplateResponse("result.html", {
                        "request": request,
                        "mode": "SQL",
                        "error": "База данных пуста. Запустите seed.sql для заполнения тестовыми данными."
                    })
                
                home_id, home_name = home_row
                
                # Получаем устройства
                cur.execute("""
                    SELECT d.id, d.name, d.serial, d.type, d.state
                    FROM devices d
                    JOIN rooms r ON r.id=d.room_id
                    WHERE r.home_id=%s
                    ORDER BY d.created_at
                    LIMIT 10;
                """, (home_id,))
                devices = cur.fetchall()
                
                # Получаем события
                cur.execute("""
                    SELECT event_type, payload, created_at
                    FROM event_logs
                    WHERE home_id=%s
                    ORDER BY created_at DESC
                    LIMIT 10;
                """, (home_id,))
                events = cur.fetchall()
                
                return templates.TemplateResponse("result.html", {
                    "request": request,
                    "mode": "SQL",
                    "home": {"id": home_id, "name": home_name},
                    "devices": devices,
                    "events": events
                })
    except Exception as e:
        return templates.TemplateResponse("result.html", {
            "request": request,
            "mode": "SQL",
            "error": str(e)
        })

@app.post("/demo/back4app", response_class=HTMLResponse)
def demo_back4app(request: Request, adapter: Back4appAdapter = Depends(get_back4app_adapter)):
    try:
        token = adapter.login()
        home_id = os.getenv("PARSE_HOME_ID")
        
        if not home_id:
            return templates.TemplateResponse("result.html", {
                "request": request,
                "mode": "Back4app",
                "error": "PARSE_HOME_ID не установлен в переменных окружения"
            })
        
        events = adapter.cloud_call("getRecentEvents", {"homeId": home_id, "limit": 10}, token)
        
        return templates.TemplateResponse("result.html", {
            "request": request,
            "mode": "Back4app",
            "home": {"id": home_id},
            "events": events or []
        })
    except Exception as e:
        return templates.TemplateResponse("result.html", {
            "request": request,
            "mode": "Back4app",
            "error": str(e)
        })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
