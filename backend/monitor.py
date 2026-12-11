import math
import os
from datetime import UTC, datetime
from uuid import uuid4

import httpx
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError

from .core import database, digest


class Sample(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    sample_id: str | None = Field(None, max_length=160)
    measured_at: AwareDatetime
    tds: float = Field(ge=0)
    ph: float = Field(ge=0, le=14)
    turbidity: float = Field(ge=0)
    temperature: float


def simulated_sample():
    minute = int(datetime.now(UTC).timestamp() // 60)
    wave = math.sin(minute / 8)
    return Sample(sample_id=f"demo-{minute}", measured_at=datetime.fromtimestamp(minute * 60, UTC),
                  tds=round(312 + 16 * wave, 1), ph=round(7.12 + 0.11 * wave, 2),
                  turbidity=round(1.3 + 0.3 * wave, 2), temperature=round(23 + 2 * wave, 1))


def fetch_sensor(email):
    url = os.getenv("SENSOR_URL", "").strip()
    owner_email = os.getenv("SENSOR_OWNER_EMAIL", "").strip().lower()
    if url and not owner_email:
        raise ValueError("Set SENSOR_OWNER_EMAIL for the configured endpoint.")
    if not url or email != owner_email:
        url = os.getenv("SIMULATOR_BASE_URL", "http://127.0.0.1:8000") + "/api/v1/simulator"
        headers = {}
        simulated = True
    else:
        token = os.getenv("SENSOR_BEARER_TOKEN")
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        simulated = False
    response = httpx.get(url, headers=headers, timeout=8)
    response.raise_for_status()
    return Sample.model_validate_json(response.content), digest(url), simulated


def acquire(owner, scheduled=False):
    with database() as cur:
        cur.execute("SELECT *,next_fetch<=now() AS due FROM monitors WHERE owner=%s FOR UPDATE SKIP LOCKED",
                    (owner,))
        monitor = cur.fetchone()
        if not monitor or (scheduled and not monitor["due"]):
            return "busy"
        try:
            cur.execute("SELECT email FROM accounts WHERE id=%s", (owner,))
            sample, source, simulated = fetch_sensor(cur.fetchone()["email"])
        except (httpx.HTTPError, ValueError, ValidationError):
            cur.execute("""UPDATE monitors SET fetch_error='Sensor unavailable or invalid response.',
                        next_fetch=now()+interval '1 hour' WHERE owner=%s""", (owner,))
            return "failed"
        key = sample.sample_id or sample.measured_at.astimezone(UTC).isoformat()
        cur.execute("""INSERT INTO readings(id,owner,source,simulated,sample_id,measured_at,tds,ph,turbidity,temperature)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(owner,source,sample_id) DO NOTHING""",
                    (uuid4(), owner, source, simulated, key, sample.measured_at,
                     sample.tds, sample.ph, sample.turbidity, sample.temperature))
        cur.execute("UPDATE monitors SET fetch_error=NULL,next_fetch=now()+interval '1 hour' WHERE owner=%s",
                    (owner,))
    return "ok"

