import logging
from contextlib import asynccontextmanager
from threading import Event, Thread
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .auth import identity, router, secret
from .core import ROOT, database, migrate
from .monitor import acquire, simulated_sample
from .reports import tick

fields = "id,simulated,sample_id,measured_at,tds,ph,turbidity,temperature,status,generated_at,report,model,error"


def worker(stop):
    while not stop.is_set():
        try:
            tick()
        except Exception:
            logging.getLogger(__name__).exception("Background cycle failed")
        stop.wait(2)


@asynccontextmanager
async def lifespan(app):
    secret()
    migrate()
    stop = Event()
    thread = Thread(target=worker, args=(stop,), daemon=True)
    thread.start()
    yield
    stop.set()
    thread.join(timeout=2)


app = FastAPI(title="Current · Water Quality Monitor", lifespan=lifespan)
app.include_router(router)


@app.get("/api/v1/simulator")
def simulator():
    return simulated_sample()


@app.get("/api/v1/dashboard")
def dashboard(owner: UUID = Depends(identity)):
    with database() as cur:
        cur.execute("SELECT next_fetch,fetch_error FROM monitors WHERE owner=%s", (owner,))
        state = cur.fetchone()
        cur.execute(f"SELECT {fields} FROM readings WHERE owner=%s ORDER BY measured_at DESC,id DESC LIMIT 1", (owner,))
        latest = cur.fetchone()
        cur.execute("""SELECT measured_at,tds,ph,turbidity,temperature FROM readings
                    WHERE owner=%s AND source=(SELECT source FROM readings WHERE id=%s)
                    ORDER BY measured_at DESC,id DESC LIMIT 24""", (owner, latest["id"] if latest else None))
        return {**state, "latest": latest, "trend": list(reversed(cur.fetchall()))}


@app.post("/api/v1/refresh")
def manual_refresh(owner: UUID = Depends(identity)):
    result = acquire(owner)
    if result == "failed":
        raise HTTPException(502, "The sensor could not provide a valid sample.")
    return {"status": result}


@app.get("/api/v1/reports")
def history(page: int = Query(1, ge=1), owner: UUID = Depends(identity)):
    with database() as cur:
        cur.execute("SELECT count(*) AS total FROM readings WHERE owner=%s AND status='ready'", (owner,))
        total = cur.fetchone()["total"]
        cur.execute("""SELECT id,measured_at,generated_at,simulated,sample_id FROM readings
                    WHERE owner=%s AND status='ready' ORDER BY generated_at DESC,id DESC LIMIT 10 OFFSET %s""",
                    (owner, (page-1)*10))
        return {"total": total, "items": cur.fetchall()}


@app.get("/api/v1/reports/{report_id}")
def detail(report_id: UUID, owner: UUID = Depends(identity)):
    with database() as cur:
        cur.execute(f"SELECT {fields} FROM readings WHERE id=%s AND owner=%s", (report_id, owner))
        result = cur.fetchone()
        if not result:
            raise HTTPException(404, "Report unavailable.")
        return result


@app.post("/api/v1/reports/{report_id}/retry")
def retry(report_id: UUID, owner: UUID = Depends(identity)):
    with database() as cur:
        cur.execute("""UPDATE readings SET status='pending',retry_at=now(),attempts=0,error=NULL
                    WHERE id=%s AND owner=%s AND status='failed' RETURNING id""", (report_id, owner))
        if not cur.fetchone():
            raise HTTPException(409, "No failed report to retry.")
    return {"status": "pending"}


dist = ROOT / "frontend/dist"
if (dist / "index.html").exists():
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/")
    @app.get("/login")
    @app.get("/dashboard")
    @app.get("/history")
    def interface():
        return FileResponse(dist / "index.html")

