import os
import sqlite3
from pathlib import Path

# Vercel's filesystem is read-only except /tmp, and /tmp is wiped between
# cold starts. Locally we keep using the real data/ folder so nothing changes
# for local development.
if os.environ.get("VERCEL"):
    DB_PATH = Path("/tmp/tracker.db")
else:
    DB_PATH = Path(__file__).resolve().parent.parent / "data" / "tracker.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS machines (
    id   INTEGER PRIMARY KEY,
    name TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS entries (
    id          INTEGER PRIMARY KEY,
    machine_id  INTEGER NOT NULL REFERENCES machines(id),
    entry_date  TEXT    NOT NULL,

    -- Day shift
    day_dsn      TEXT,
    day_st       TEXT,
    day_lc       INTEGER,
    day_nd       INTEGER,
    day_nd_bl    INTEGER,
    day_notes    TEXT,
    day_stitches INTEGER,

    -- Night shift
    night_dsn      TEXT,
    night_st       TEXT,
    night_lc       INTEGER,
    night_nd       INTEGER,
    night_nd_bl    INTEGER,
    night_notes    TEXT,
    night_stitches INTEGER,

    UNIQUE (machine_id, entry_date)
);

CREATE TABLE IF NOT EXISTS gatepasses (
    id           INTEGER PRIMARY KEY,
    serial_no    INTEGER,
    gate_pass_no INTEGER,
    entry_date   TEXT,
    name_to      TEXT,
    design       TEXT,
    total_pcs    INTEGER,
    wt           REAL,
    fresh        INTEGER,
    sample       INTEGER,
    b_gr         INTEGER,
    remarks      TEXT
);

CREATE TABLE IF NOT EXISTS raw_stock (
    id         INTEGER PRIMARY KEY,
    entry_date TEXT,
    qty        REAL,
    price      REAL,
    desc       TEXT,
    total      REAL,
    name       TEXT,
    r_stock    TEXT,
    remarks    TEXT,
    remarks2   TEXT
);
"""


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Real production data imported from Hassan-Production.xlsx (June 16 - August
# 27, 2026). Each row: entry_date, day_dsn, day_st, day_lc, day_nd, day_nd_bl,
# day_notes, day_stitches, night_dsn, night_st, night_lc, night_nd,
# night_nd_bl, night_notes, night_stitches.
_SEED_ROWS = [
    ('2026-06-16', 'AB22001', '628', 193, 25, None, 'E.F', 242408, None, None, None, None, None, None, None),
    ('2026-06-17', 'AB22001', '628', 228, 45, None, None, 286368, 'AB22001', '628', 155, 25, None, 'E.F', 200960),
    ('2026-06-18', 'AB22001', '628', 236, None, None, 'E.F', 296416, 'AB22001', '628', 174, 50, None, None, 219504),
    ('2026-06-19', 'AB01', '636', 167, None, None, 'FRIDAY', 212414, 'AB1001', '638', 202, 25, None, 'E.F', 256944),
    ('2026-06-20', 'AB1001', '638', 120, 50, None, 'E.F', 152640, '101LZA', '628', 152, 40, None, 'E.F', 190912),
    ('2026-06-21', '101LZA', '628', 211, 90, None, 'NEEDLE', 265016, '101LZA', '628', 211, 40, None, 'E.F', 265016),
    ('2026-06-22', '101LZA', '628', 97, 25, None, 'M.F', 121832, '103LZA/101LZA', '628', 203, 35, None, 'E.F', 253420),
    ('2026-06-23', '103LZA', '628', 233, 30, None, 'M.F', 288148, '104LZA', '610', 232, 30, None, 'E.F', 283040),
    ('2026-06-24', '104LZA', '610', 263, 20, None, None, 320860, None, None, None, None, None, None, None),
    ('2026-06-25', None, None, None, None, None, None, None, '105LZA', '638', 197, 35, None, 'E.F', 251372),
    ('2026-06-26', None, None, None, None, None, None, None, None, None, None, None, None, None, None),
    ('2026-06-27', '105LZA', '638', 209, 15, None, 'M.F', 266684, '105LZA', '638', 182, 15, None, 'M.F', 232232),
    ('2026-06-28', '105LZA', '638', 67, 15, None, 'M.F', 85492, '105LZA', '638', None, None, None, None, None),
    ('2026-06-29', '105LZA', '638', 70, 10, None, 'M.F', 89320, '107LZA', '644', 144, 15, None, 'M.F', 185472),
    ('2026-06-30', '107LZA', '644', 127, None, None, 'M.F', 163578, '107LZA', '644', 204, 90, None, 'M.F', 263752),
    ('2026-07-01', '107LZA', '644', 237, 15, None, 'M.F', 305256, '107LZA', '644', 199, 15, None, 'E.F', 256312),
    ('2026-07-02', '107LZA', '644', 226, 28, None, 'M.F', 291088, 'ZA107LZA', '644', None, None, None, None, None),
    ('2026-07-03', None, None, None, None, None, None, None, None, None, None, None, None, None, None),
    ('2026-07-04', '108LZA', '616', 102, 10, None, 'THREADS', 130704, '108LZA', '616', 116, 15, None, 'THREADS', 142912),
    ('2026-07-05', '108LZA', '616', 235, 20, None, 'M.F', 589520, '108LZA', '616', 222, 24, None, 'E.F', 273504),
    ('2026-07-06', '108LZA', '616', 248, 15, None, None, 305536, '108LZA', '616', 220, 15, None, 'E.F', 271040),
    ('2026-07-07', '108LZA', '616', 247, 10, None, None, 304304, '2ZK', '651', 211, 57, None, 'E.F', 274722),
    ('2026-07-08', '2ZK', '651', 234, 10, None, None, 304668, '2ZK', '651', 210, 19, None, 'E.F', 273420),
    ('2026-07-09', '2ZK', '651', 224, 17, None, None, 291648, '2ZK', '651', 187, 15, None, 'E.F', 243474),
    ('2026-07-10', None, None, None, None, None, None, None, None, None, None, None, None, None, None),
    ('2026-07-11', '2ZK / 110LZA', '678', 222, 15, None, 'M.F', 294120, None, None, None, None, None, None, None),
    ('2026-07-12', '110LZA', '678', 92, 10, None, 'M.F', 124752, None, None, None, None, None, None, None),
    ('2026-07-13', None, None, None, None, None, None, None, None, None, None, None, None, None, None),
    ('2026-07-14', '110LZA', '678', 221, 22, None, None, 299676, '105LZA/110LZA', '678/638', 201, 15, None, 'E.F', 225978),
    ('2026-07-15', '108LZA / 105/LZA', '628', 170, 15, 60, 'M.F', 216524, None, None, None, None, None, None, None),
    ('2026-07-16', None, None, None, None, None, None, None, '108LZA', '616', 148, 15, None, 'E.F', 182336),
    ('2026-07-17', '101LZA', '628', 225, 15, 30, 'M.F', 278928, None, None, None, None, None, None, None),
    ('2026-07-18', '101LZA', '628', 199, 15, 0, 'E.F', 249944, '101LZA', '628', 15, None, 80, 'E.F', 18840),
    ('2026-07-19', '101LZA', '628', 228, 15, 65, 'E.F', 286368, None, None, 222, 15, 50, 'E.F', 280532),
    ('2026-07-20', '105LZA', '638', 237, 15, 90, 'M.F', 302412, None, None, 216, 15, 75, 'E.F', 276840),
    ('2026-07-21', '112LZA', '674', 213, 25, 50, 'compressor', 287124, '112LZA', '674', 207, 15, 35, 'E.F', 279038),
    ('2026-07-22', '112LZA', '674', 204, 10, 25, 'E.F', 274992, None, None, None, None, None, None, None),
    ('2026-07-23', '112LZA', '674', 222, 10, 100, None, 299256, '113LZA/112LZA', None, 196, 25, 75, 'E.F', 254352),
    ('2026-07-24', '113LZA', '630', 224, 15, 60, 'THREADS', 282240, '114LZA', None, 110, 20, 40, 'THREADS', 139406),
    ('2026-07-25', '114LZA', '633', 221, 20, 90, 'THREADS', 277493, '114LZA', None, 110, 20, 90, 'THREADS', 139406),
    ('2026-07-26', '114LZA', '633', 220, 20, 70, 'THREADS', 278813, '114LZA', '633', 187, 15, 55, 'E.F', 236742),
    ('2026-07-27', '114LZA', '633', 234, 25, 30, None, 286556, '114LZA', '633', 186, 15, 15, 'E.F', 235476),
    ('2026-07-28', '113LZA/114LZA', '633', 245, 15, 0, None, 309924, '113LZA/112LZA', '630', 209, 20, 80, 'E.F', 263340),
    ('2026-07-29', '113LZA/115LZA', '648', 222, 20, 60, 'CLOTH', 281880, '115LZA', '648', 219, 20, 40, 'E.F', 283824),
    ('2026-07-30', '115LZA', '648', 236, 15, 25, None, 305856, '115LZA', '648', 171, 20, 5, 'E.F', 221616),
    ('2026-07-31', '115LZA', '648', 213, 15, 90, None, 276048, '115LZA', '648', 192, 15, 75, None, 248832),
    ('2026-08-01', '115LZA', '648', 192, 20, 55, 'E.F', 248832, '115LZA', '648', 199, 31, 24, 'E.F', 257904),
    ('2026-08-02', '115ZA/116LZA', '648', 64, 20, 4, 'E.F', 215108, '116LZA', '627', 200, 26, 74, 'E.F', 250800),
    ('2026-08-03', '116LZA', '627', 223, 20, 54, 'M.F', 279642, '116LZA', '627', 202, 17, 38, 'E.F', 253308),
    ('2026-08-04', '116LZA', '627', 221, 40, 0, None, 277134, '116LZA', '627', 213, 15, 85, 'E.F', 267102),
    ('2026-08-05', '116LZA', '627', 200, 20, 65, 'E.F', 250800, '116LZA', '627', 231, 15, 50, 'E.F', 289674),
    ('2026-08-06', '116LZA', '627', 244, 18, 42, None, 305976, '116LZA', '627', 140, 15, 27, 'E.F', 175560),
    ('2026-08-07', '39ZA', '713', 66, 10, 17, 'M.F', 47058, '39ZA', '713', 168, 12, 5, 'E.F', 238568),
    ('2026-08-08', '39ZA', '713', 196, 15, 90, 'E.F', 279496, '39ZA', '713', 160, 15, 75, 'E.F', 228160),
    ('2026-08-09', '39ZA', '713', 196, None, 60, 'E.F', 279496, '39ZA', '713', 210, 15, 45, None, 299460),
    ('2026-08-10', '39ZA', '713', 213, 15, 30, None, 303738, '39ZA', '713', 205, 15, 15, 'E.F', 292330),
    ('2026-08-11', '39ZA / 119LZA', '745/713', 219, 15, 0, None, 159539, '119LZA', '745', 186, 15, 85, 'E.F', 277140),
    ('2026-08-12', '119LZA', '745', 201, 15, 60, None, 299490, '119LZA', '745', 196, 20, 40, None, 292040),
    ('2026-08-13', '119LZA', '745', None, 15, 25, 'THREAD CHANGE', 151980, '119LZA', '745', 206, 20, 5, None, 306910),
    ('2026-08-14', '119LZA', '745', 206, 15, 85, None, 305120, None, None, None, None, None, None, None),
    ('2026-08-15', '119LZA/121LZA', '745/675', 184, 28, 50, None, 268200, '121LZA', '675', 218, 15, 35, 'E.F', 294300),
    ('2026-08-16', '122LZA', '675', 235, 22, 13, None, 317250, '122LZA', '675', 225, 16, None, None, 303750),
    ('2026-08-17', '122LZA', '675', 245, 16, 80, None, 330750, '122LZA', '675', 238, 15, 66, None, 321300),
    ('2026-08-18', '123LZA', '675/623', 229, 15, 50, None, 298126, '123LZA', '623', 223, 15, 35, None, 302778),
    ('2026-08-19', '123LZA', '623', 246, 15, 20, None, 306516, '123LZA', '623', 259, 15, 5, None, 322714),
    ('2026-08-20', '123LZA/124LZA', '623/662', 234, 15, 90, None, 292500, '124LZA', '662', 235, 15, 75, None, 311140),
    ('2026-08-21', '124LZA', '662', 230, 20, 55, None, 304520, '124LZA', '662', 229, 15, 40, None, 303196),
    ('2026-08-22', '125LZA', '662', 238, 15, 25, None, 315112, '125LZA', '662', 236, 15, 10, None, 312464),
    ('2026-08-23', '125LZA', '670', 230, 20, 90, None, 308200, '125LZA/126LZA', '670/612', 217, 15, 75, None, 277208),
    ('2026-08-24', '126LZA', '612', 238, 20, 52, None, 291312, '126LZA', '612', 249, 15, 47, None, 304776),
    ('2026-08-25', None, None, None, None, None, None, None, None, None, None, None, None, None, None),
    ('2026-08-26', None, None, None, None, None, None, None, None, None, None, None, None, None, None),
    ('2026-08-27', None, None, None, None, None, None, None, None, None, None, None, None, None, None),
]


def _seed_demo_data(conn: sqlite3.Connection) -> None:
    """Populate the real production data (imported from
    Hassan-Production.xlsx) so a fresh /tmp database (e.g. right after a
    Vercel cold start) isn't empty."""
    if conn.execute("SELECT 1 FROM machines LIMIT 1").fetchone():
        return
    cur = conn.execute("INSERT INTO machines (name) VALUES (?)", ("Saurer 1",))
    machine_id = cur.lastrowid
    conn.executemany(
        """
        INSERT INTO entries (
            machine_id, entry_date,
            day_dsn, day_st, day_lc, day_nd, day_nd_bl, day_notes, day_stitches,
            night_dsn, night_st, night_lc, night_nd, night_nd_bl, night_notes, night_stitches
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [(machine_id, *row) for row in _SEED_ROWS],
    )
    conn.commit()


# Real gate pass records imported from Hassan-Production 2.xlsx (Gatepass
# sheet). Each row: serial_no, gate_pass_no, entry_date, name_to, design,
# total_pcs, wt, fresh, sample, b_gr, remarks.
_GATEPASS_SEED = [
    (1351, 1653, '2026-07-08', 'IMRAN', None, 2720, None, 2692, None, 28, None),
    (1352, None, None, None, None, None, None, None, None, None, None),
    (1353, None, '2026-07-20', 'IMRAN', '108', 3290, None, 3154, 54, 32, None),
    (1354, None, '2026-07-20', 'IMRAN', '104LZA', 2074, None, 1998, 74, 2, None),
    (1355, 1657, '2026-07-22', 'IMRAN', '101LZA', 3107, None, 3024, 70, 13, None),
    (1357, None, '2026-07-24', 'IMRAN', '2ZK', 2418, None, 2354, 64, 0, None),
    (1356, None, '2026-07-24', 'IMRAN', '105LZA', 3132, None, 3100, 20, 12, None),
    (1358, 1661, '2026-07-27', 'FAHAD', 'AB01', 2230, None, 2012, 218, 0, None),
    (1359, 1662, '2026-07-29', 'PAPU BUKRAM', '110LZA', 2258, None, 1699, None, 6, None),
    (None, None, None, None, '105LZA', None, None, None, 105, None, None),
    (None, None, None, None, '105LZA', None, None, None, 105, None, None),
    (None, None, None, None, '114LZA', None, None, None, 120, None, None),
    (None, None, None, None, '112LZA', None, None, None, 111, None, None),
    (1360, 1663, '2026-07-31', 'NADEEM', '114LZA', 2749, None, 2743, None, 6, None),
    (1361, 1664, '2026-07-31', 'CHANGZAIB', None, 5117, None, None, None, None, None),
    (None, None, None, None, '103LZA', None, None, 438, 20, None, None),
    (None, None, None, None, 'KKF', None, None, 238, 18, 2, None),
    (None, None, None, None, 'AB22', None, None, 2150, 132, 6, None),
    (None, None, None, None, '112LZA', None, None, 2113, None, None, None),
    (1362, 1665, '2026-08-04', 'CHANGZAIB', '115LZA', 3234, 318.6, 3161, 56, 17, None),
    (1363, 1666, '2026-08-11', 'IMRAN', None, 3922, 383, None, None, None, None),
    (None, None, None, None, '116LZA', None, None, 3706, None, None, None),
    (None, None, None, None, '120LZA', None, None, 214, None, None, None),
    (None, None, None, None, '117LZA', None, None, None, 2, None, '120*117*111'),
    (1364, None, '2026-08-15', 'IMRAN', '113LZA', 1439, 138.75, 1439, None, None, None),
    (1365, None, '2026-08-15', 'IMRAN', '39LZA', 2830, 320.4, None, None, None, None),
    (1366, 1669, '2026-08-19', 'IMRAN', '119ZA', 2518, 275.8, 2516, None, 2, None),
    (1367, 1670, '2026-08-25', 'IMRAN', '122LZA', 2776, 280.5, 2772, None, 4, None),
    (None, None, None, None, '123LZA', 2150, 210.9, 2150, None, None, None),
]

# Real raw-stock purchase records imported from Hassan-Production 2.xlsx
# (Raw Stock sheet). Each row: entry_date, qty, price, desc, total, name,
# r_stock, remarks, remarks2.
_RAWSTOCK_SEED = [
    ('2026-05-11', 400, 780, 'BOBIN 400kG 20 CTN', 312000, 'KASHIF UMER', 'BOBIN', '400 KG  20CTN', None),
    ('2026-05-14', 33.6, 760, 'THREADS', 25536, 'ZAKIR', 'THREADS', '33.60 KG THREADS', None),
    ('2026-05-17', 1320.5, 755, ' POLYSTER 150/2 1320.500KG', 996978, 'ZAKIR', 'THREAD', 'CTN', '40CTN 1320.500KG'),
    ('2026-06-03', 25, 34000, 'PAPER ROLL', 850000, 'ZAKIR', 'PAPER ROLL', 'ROLL', '38GSM'),
    ('2026-06-05', 165.45, 760, 'THREAD', 125742, 'ZAKIR', 'THREAD', None, '165.450KG'),
    ('2026-06-10', 1405.5, 745, 'THREAD', 1047098, 'ZAKIR', 'THREAD', 'CTN', '1405.500KG'),
    ('2026-07-18', 2028.5, 685, 'THREAD', 1389522, 'ZAKIR', 'THREAD', 'CTN', '2028.500kg'),
    ('2026-07-19', 30, 740, 'BOBBIN', 444000, 'ZAKIR', 'BOBBIN', 'CTN', '600kg'),
    ('2026-07-29', 50, 33000, 'PAPER', 1650000, 'VICTORIA', 'PAPER', 'ROLL', None),
]


def _seed_gatepass_data(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT 1 FROM gatepasses LIMIT 1").fetchone():
        return
    conn.executemany(
        """
        INSERT INTO gatepasses (
            serial_no, gate_pass_no, entry_date, name_to, design,
            total_pcs, wt, fresh, sample, b_gr, remarks
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        _GATEPASS_SEED,
    )
    conn.commit()


def _seed_rawstock_data(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT 1 FROM raw_stock LIMIT 1").fetchone():
        return
    conn.executemany(
        """
        INSERT INTO raw_stock (
            entry_date, qty, price, desc, total, name, r_stock, remarks, remarks2
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        _RAWSTOCK_SEED,
    )
    conn.commit()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA)
        _seed_demo_data(conn)
        _seed_gatepass_data(conn)
        _seed_rawstock_data(conn)
