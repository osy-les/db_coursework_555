from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from starlette.templating import Jinja2Templates

from app.db import get_db, engine
from app import models, crud

app = FastAPI(title="Integration DB Demo")

templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.on_event("startup")
def on_startup():
    # таблицы создаются SQL-скриптом; но для удобства оставляем и ORM-синхронизацию
    models.Base.metadata.create_all(bind=engine)

@app.get("/", response_class=HTMLResponse)
def index(request: Request, q: str | None = None, db: Session = Depends(get_db)):
    rows = crud.search_products(db, q or "", limit=50)
    items = [{"product": p, "min_price": float(min_price)} for p, min_price in rows]
    return templates.TemplateResponse("index.html", {"request": request, "q": q or "", "items": items})

@app.get("/product/{product_id}", response_class=HTMLResponse)
def product_page(product_id: int, request: Request, db: Session = Depends(get_db)):
    product = crud.get_product(db, product_id)
    if not product:
        return HTMLResponse("Not found", status_code=404)
    offers = [{"offer": o, "source_name": s} for o, s in crud.get_offers(db, product_id)]
    return templates.TemplateResponse("product.html", {"request": request, "product": product, "offers": offers})
