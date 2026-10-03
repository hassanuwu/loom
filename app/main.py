from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.database import get_connection, init_db

app = FastAPI()

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
if STATIC_DIR.is_dir():
    app.mount("/ui", StaticFiles(directory=STATIC_DIR, html=True), name="ui")


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/")
def root() -> RedirectResponse:
    return RedirectResponse("/ui/home.html")


ENTRY_COLUMNS = (
    "day_dsn", "day_st", "day_lc", "day_nd", "day_nd_bl", "day_notes", "day_stitches",
    "night_dsn", "night_st", "night_lc", "night_nd", "night_nd_bl", "night_notes", "night_stitches",
)


class MachineCreate(BaseModel):
    name: str = Field(min_length=1)


class MachineOut(BaseModel):
    id: int
    name: str


class EntryUpsert(BaseModel):
    entry_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    day_dsn: str | None = None
    day_st: str | None = None
    day_lc: int | None = None
    day_nd: int | None = None
    day_nd_bl: int | None = None
    day_notes: str | None = None
    day_stitches: int | None = None
    night_dsn: str | None = None
    night_st: str | None = None
    night_lc: int | None = None
    night_nd: int | None = None
    night_nd_bl: int | None = None
    night_notes: str | None = None
    night_stitches: int | None = None


def _month_range(year: int, month: int) -> tuple[str, str]:
    if month < 1 or month > 12:
        raise HTTPException(status_code=422, detail="month must be between 1 and 12")
    start = f"{year:04d}-{month:02d}-01"
    if month == 12:
        end = f"{year + 1:04d}-01-01"
    else:
        end = f"{year:04d}-{month + 1:02d}-01"
    return start, end


def _require_machine(conn, machine_id: int) -> None:
    if not conn.execute("SELECT 1 FROM machines WHERE id = ?", (machine_id,)).fetchone():
        raise HTTPException(status_code=404, detail="Machine not found")


def _row_to_dict(row) -> dict:
    return dict(row)


def _fetch_entry(conn, machine_id: int, entry_date: str) -> dict | None:
    row = conn.execute(
        """
        SELECT id, machine_id, entry_date,
               day_dsn, day_st, day_lc, day_nd, day_nd_bl, day_notes, day_stitches,
               night_dsn, night_st, night_lc, night_nd, night_nd_bl, night_notes, night_stitches
        FROM entries
        WHERE machine_id = ? AND entry_date = ?
        """,
        (machine_id, entry_date),
    ).fetchone()
    return _row_to_dict(row) if row else None


@app.post("/api/machines", response_model=MachineOut, status_code=201)
def create_machine(body: MachineCreate) -> MachineOut:
    with get_connection() as conn:
        if conn.execute("SELECT 1 FROM machines WHERE name = ?", (body.name,)).fetchone():
            raise HTTPException(status_code=409, detail="Machine name already exists")
        cur = conn.execute("INSERT INTO machines (name) VALUES (?)", (body.name,))
        conn.commit()
        return MachineOut(id=cur.lastrowid, name=body.name)


@app.get("/api/machines", response_model=list[MachineOut])
def list_machines() -> list[MachineOut]:
    with get_connection() as conn:
        rows = conn.execute("SELECT id, name FROM machines ORDER BY id").fetchall()
        return [MachineOut(id=r["id"], name=r["name"]) for r in rows]


@app.delete("/api/machines/{machine_id}", status_code=204)
def delete_machine(machine_id: int) -> None:
    with get_connection() as conn:
        _require_machine(conn, machine_id)
        conn.execute("DELETE FROM entries WHERE machine_id = ?", (machine_id,))
        conn.execute("DELETE FROM machines WHERE id = ?", (machine_id,))
        conn.commit()


@app.put("/api/entries/{machine_id}")
def upsert_entry(machine_id: int, body: EntryUpsert) -> dict:
    with get_connection() as conn:
        _require_machine(conn, machine_id)
        values = [machine_id, body.entry_date] + [getattr(body, col) for col in ENTRY_COLUMNS]
        placeholders = ", ".join("?" for _ in range(2 + len(ENTRY_COLUMNS)))
        columns = "machine_id, entry_date, " + ", ".join(ENTRY_COLUMNS)
        updates = ", ".join(f"{col} = excluded.{col}" for col in ENTRY_COLUMNS)
        conn.execute(
            f"""
            INSERT INTO entries ({columns})
            VALUES ({placeholders})
            ON CONFLICT (machine_id, entry_date) DO UPDATE SET {updates}
            """,
            values,
        )
        conn.commit()
        entry = _fetch_entry(conn, machine_id, body.entry_date)
        if entry is None:
            raise HTTPException(status_code=500, detail="Entry upsert failed")
        return entry


@app.get("/api/entries/{machine_id}/{entry_date}")
def get_entry(machine_id: int, entry_date: str) -> dict:
    with get_connection() as conn:
        _require_machine(conn, machine_id)
        entry = _fetch_entry(conn, machine_id, entry_date)
        if entry is None:
            raise HTTPException(status_code=404, detail="Entry not found")
        return entry


@app.delete("/api/entries/{machine_id}/{entry_date}", status_code=204)
def delete_entry(machine_id: int, entry_date: str) -> None:
    with get_connection() as conn:
        _require_machine(conn, machine_id)
        cur = conn.execute(
            "DELETE FROM entries WHERE machine_id = ? AND entry_date = ?",
            (machine_id, entry_date),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Entry not found")


@app.get("/api/entries/{machine_id}")
def list_month_entries(
    machine_id: int,
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
) -> list[dict]:
    start, end = _month_range(year, month)
    with get_connection() as conn:
        _require_machine(conn, machine_id)
        rows = conn.execute(
            """
            SELECT
                id, machine_id, entry_date,
                day_dsn, day_st, day_lc, day_nd, day_nd_bl, day_notes, day_stitches,
                night_dsn, night_st, night_lc, night_nd, night_nd_bl, night_notes, night_stitches,
                COALESCE(day_stitches, 0) + COALESCE(night_stitches, 0) AS day_total,
                SUM(COALESCE(day_stitches, 0) + COALESCE(night_stitches, 0)) OVER (
                    ORDER BY entry_date ROWS UNBOUNDED PRECEDING
                ) AS running_total
            FROM entries
            WHERE machine_id = ?
              AND entry_date >= ?
              AND entry_date < ?
            ORDER BY entry_date
            """,
            (machine_id, start, end),
        ).fetchall()
        return [_row_to_dict(r) for r in rows]


@app.get("/api/stats/{machine_id}/{year}/{month}")
def get_month_stats(machine_id: int, year: int, month: int) -> dict:
    if month < 1 or month > 12:
        raise HTTPException(status_code=422, detail="month must be between 1 and 12")
    start, end = _month_range(year, month)
    with get_connection() as conn:
        _require_machine(conn, machine_id)
        row = conn.execute(
            """
            WITH daily AS (
                SELECT
                    COALESCE(day_stitches, 0) + COALESCE(night_stitches, 0) AS day_total,
                    COALESCE(day_lc, 0) + COALESCE(night_lc, 0) AS lace_count,
                    COALESCE(day_nd, 0) + COALESCE(night_nd, 0) AS needle_down,
                    COALESCE(day_nd_bl, 0) + COALESCE(night_nd_bl, 0) AS needle_broken
                FROM entries
                WHERE machine_id = ?
                  AND entry_date >= ?
                  AND entry_date < ?
            )
            SELECT
                COALESCE(SUM(day_total), 0) AS total_stitches,
                COALESCE(SUM(CASE WHEN day_total > 0 THEN 1 ELSE 0 END), 0) AS active_days,
                COALESCE(SUM(CASE WHEN day_total = 0 THEN 1 ELSE 0 END), 0) AS idle_days,
                CASE
                    WHEN SUM(CASE WHEN day_total > 0 THEN 1 ELSE 0 END) > 0
                    THEN CAST(SUM(day_total) AS REAL)
                         / SUM(CASE WHEN day_total > 0 THEN 1 ELSE 0 END)
                    ELSE 0
                END AS avg_per_active_day,
                COALESCE(SUM(lace_count), 0) AS total_lace_count,
                COALESCE(SUM(needle_down), 0) AS total_needle_down,
                COALESCE(SUM(needle_broken), 0) AS total_needle_broken
            FROM daily
            """,
            (machine_id, start, end),
        ).fetchone()
        return _row_to_dict(row)


# ---------------------------------------------------------------------------
# Gate Pass
# ---------------------------------------------------------------------------

GATEPASS_COLUMNS = (
    "serial_no", "gate_pass_no", "entry_date", "name_to", "design",
    "total_pcs", "wt", "fresh", "sample", "b_gr", "remarks",
)


class GatepassUpsert(BaseModel):
    serial_no: int | None = None
    gate_pass_no: int | None = None
    entry_date: str | None = None
    name_to: str | None = None
    design: str | None = None
    total_pcs: int | None = None
    wt: float | None = None
    fresh: int | None = None
    sample: int | None = None
    b_gr: int | None = None
    remarks: str | None = None


@app.get("/api/gatepasses")
def list_gatepasses() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, serial_no, gate_pass_no, entry_date, name_to, design, "
            "total_pcs, wt, fresh, sample, b_gr, remarks FROM gatepasses "
            "ORDER BY id"
        ).fetchall()
        return [_row_to_dict(r) for r in rows]


@app.post("/api/gatepasses", status_code=201)
def create_gatepass(body: GatepassUpsert) -> dict:
    with get_connection() as conn:
        columns = ", ".join(GATEPASS_COLUMNS)
        placeholders = ", ".join("?" for _ in GATEPASS_COLUMNS)
        values = [getattr(body, col) for col in GATEPASS_COLUMNS]
        cur = conn.execute(
            f"INSERT INTO gatepasses ({columns}) VALUES ({placeholders})", values
        )
        conn.commit()
        row = conn.execute(
            "SELECT id, serial_no, gate_pass_no, entry_date, name_to, design, "
            "total_pcs, wt, fresh, sample, b_gr, remarks FROM gatepasses WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return _row_to_dict(row)


@app.delete("/api/gatepasses/{gatepass_id}", status_code=204)
def delete_gatepass(gatepass_id: int) -> None:
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM gatepasses WHERE id = ?", (gatepass_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Gate pass not found")


# ---------------------------------------------------------------------------
# Raw Stock
# ---------------------------------------------------------------------------

RAWSTOCK_COLUMNS = (
    "entry_date", "qty", "price", "desc", "total", "name", "r_stock", "remarks", "remarks2",
)


class RawStockUpsert(BaseModel):
    entry_date: str | None = None
    qty: float | None = None
    price: float | None = None
    desc: str | None = None
    total: float | None = None
    name: str | None = None
    r_stock: str | None = None
    remarks: str | None = None
    remarks2: str | None = None


@app.get("/api/rawstock")
def list_rawstock() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, entry_date, qty, price, desc, total, name, r_stock, "
            "remarks, remarks2 FROM raw_stock ORDER BY id"
        ).fetchall()
        return [_row_to_dict(r) for r in rows]


@app.post("/api/rawstock", status_code=201)
def create_rawstock(body: RawStockUpsert) -> dict:
    with get_connection() as conn:
        columns = ", ".join(RAWSTOCK_COLUMNS)
        placeholders = ", ".join("?" for _ in RAWSTOCK_COLUMNS)
        values = [getattr(body, col) for col in RAWSTOCK_COLUMNS]
        cur = conn.execute(
            f"INSERT INTO raw_stock ({columns}) VALUES ({placeholders})", values
        )
        conn.commit()
        row = conn.execute(
            "SELECT id, entry_date, qty, price, desc, total, name, r_stock, "
            "remarks, remarks2 FROM raw_stock WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return _row_to_dict(row)


@app.delete("/api/rawstock/{rawstock_id}", status_code=204)
def delete_rawstock(rawstock_id: int) -> None:
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM raw_stock WHERE id = ?", (rawstock_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Raw stock entry not found")
