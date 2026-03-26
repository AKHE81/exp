"""
Database layer — auto-selects backend:
  - PostgreSQL (asyncpg) when DATABASE_URL is set  → Render / production
  - SQLite (aiosqlite)   when DATABASE_URL is unset → local development
"""
import os
import aiosqlite

DB_PATH = os.path.join(os.path.dirname(__file__), "bern.db")
DATABASE_URL = os.getenv("DATABASE_URL")
USE_PG = bool(DATABASE_URL)

if USE_PG:
    import asyncpg
    _pool = None

    async def _pg_pool():
        global _pool
        if _pool is None:
            _pool = await asyncpg.create_pool(DATABASE_URL)
        return _pool


# ── Init ───────────────────────────────────────────────────────────────────

async def init_db():
    if USE_PG:
        pool = await _pg_pool()
        async with pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id BIGINT PRIMARY KEY,
                    username TEXT, full_name TEXT,
                    role TEXT DEFAULT 'citizen',
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS balances (
                    user_id BIGINT PRIMARY KEY REFERENCES users(user_id),
                    amount NUMERIC DEFAULT 1000,
                    updated_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS transactions (
                    id SERIAL PRIMARY KEY, user_id BIGINT,
                    amount NUMERIC, type TEXT, description TEXT,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS work_logs (
                    id SERIAL PRIMARY KEY, user_id BIGINT,
                    work_type TEXT, started_at TIMESTAMPTZ,
                    ended_at TIMESTAMPTZ, earned NUMERIC DEFAULT 0,
                    status TEXT DEFAULT 'active'
                );
                CREATE TABLE IF NOT EXISTS service_logs (
                    id SERIAL PRIMARY KEY, user_id BIGINT,
                    service_type TEXT, started_at TIMESTAMPTZ,
                    ended_at TIMESTAMPTZ, cost NUMERIC DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS penalties (
                    id SERIAL PRIMARY KEY, user_id BIGINT,
                    reason TEXT, amount NUMERIC DEFAULT 0,
                    warnings INT DEFAULT 0,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS properties (
                    id SERIAL PRIMARY KEY, name TEXT,
                    description TEXT, owner_id BIGINT,
                    price NUMERIC, created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS auctions (
                    id SERIAL PRIMARY KEY, item_name TEXT,
                    description TEXT, start_price NUMERIC,
                    current_price NUMERIC, current_bidder BIGINT,
                    status TEXT DEFAULT 'active',
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    ended_at TIMESTAMPTZ
                );
                CREATE TABLE IF NOT EXISTS photo_queue (
                    id SERIAL PRIMARY KEY, user_id BIGINT,
                    file_id TEXT, work_type TEXT, description TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS admin_logs (
                    id SERIAL PRIMARY KEY, admin_id BIGINT,
                    action TEXT, target_user_id BIGINT,
                    details TEXT, created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS groups (
                    chat_id BIGINT PRIMARY KEY, title TEXT,
                    joined_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS proof_queue (
                    id SERIAL PRIMARY KEY, user_id BIGINT,
                    file_id TEXT, action_type TEXT,
                    description TEXT, status TEXT DEFAULT 'pending',
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)
    else:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY, username TEXT,
                    full_name TEXT, role TEXT DEFAULT 'citizen',
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS balances (
                    user_id INTEGER PRIMARY KEY, amount REAL DEFAULT 1000,
                    updated_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    amount REAL, type TEXT, description TEXT,
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS work_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    work_type TEXT, started_at TEXT, ended_at TEXT,
                    earned REAL DEFAULT 0, status TEXT DEFAULT 'active'
                );
                CREATE TABLE IF NOT EXISTS service_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    service_type TEXT, started_at TEXT, ended_at TEXT,
                    cost REAL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS penalties (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    reason TEXT, amount REAL DEFAULT 0, warnings INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS properties (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT,
                    description TEXT, owner_id INTEGER, price REAL,
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS auctions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, item_name TEXT,
                    description TEXT, start_price REAL, current_price REAL,
                    current_bidder INTEGER, status TEXT DEFAULT 'active',
                    created_at TEXT DEFAULT (datetime('now')), ended_at TEXT
                );
                CREATE TABLE IF NOT EXISTS photo_queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    file_id TEXT, work_type TEXT, description TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS admin_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, admin_id INTEGER,
                    action TEXT, target_user_id INTEGER, details TEXT,
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS groups (
                    chat_id INTEGER PRIMARY KEY, title TEXT,
                    joined_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS proof_queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    file_id TEXT, action_type TEXT, description TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT DEFAULT (datetime('now'))
                );
            """)
            await db.commit()


# ── Generic helpers ────────────────────────────────────────────────────────

async def _fetchone(query: str, *args):
    if USE_PG:
        pool = await _pg_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(query, *args)
            return dict(row) if row else None
    else:
        async with aiosqlite.connect(DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(query.replace("$1","?").replace("$2","?").replace("$3","?").replace("$4","?").replace("$5","?"), args)
            row = await cur.fetchone()
            return dict(row) if row else None


async def _fetchall(query: str, *args):
    if USE_PG:
        pool = await _pg_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(query, *args)
            return [dict(r) for r in rows]
    else:
        async with aiosqlite.connect(DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            q = query
            for i in range(10, 0, -1):
                q = q.replace(f"${i}", "?")
            cur = await db.execute(q, args)
            rows = await cur.fetchall()
            return [dict(r) for r in rows]


async def _execute(query: str, *args):
    if USE_PG:
        pool = await _pg_pool()
        async with pool.acquire() as conn:
            await conn.execute(query, *args)
    else:
        async with aiosqlite.connect(DB_PATH) as db:
            q = query
            for i in range(10, 0, -1):
                q = q.replace(f"${i}", "?")
            await db.execute(q, args)
            await db.commit()


async def _insert_returning_id(query: str, *args) -> int:
    if USE_PG:
        pool = await _pg_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(query + " RETURNING id", *args)
            return row["id"]
    else:
        async with aiosqlite.connect(DB_PATH) as db:
            q = query
            for i in range(10, 0, -1):
                q = q.replace(f"${i}", "?")
            cur = await db.execute(q, args)
            await db.commit()
            return cur.lastrowid


# ── Users ──────────────────────────────────────────────────────────────────

async def get_or_create_user(user_id: int, username: str, full_name: str):
    if USE_PG:
        pool = await _pg_pool()
        async with pool.acquire() as conn:
            user = await conn.fetchrow("SELECT * FROM users WHERE user_id=$1", user_id)
            if not user:
                await conn.execute("INSERT INTO users(user_id,username,full_name) VALUES($1,$2,$3)", user_id, username, full_name)
                await conn.execute("INSERT INTO balances(user_id,amount) VALUES($1,1000)", user_id)
            return await conn.fetchrow("SELECT * FROM users WHERE user_id=$1", user_id)
    else:
        async with aiosqlite.connect(DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
            user = await cur.fetchone()
            if not user:
                await db.execute("INSERT INTO users(user_id,username,full_name) VALUES(?,?,?)", (user_id, username, full_name))
                await db.execute("INSERT INTO balances(user_id,amount) VALUES(?,1000)", (user_id,))
                await db.commit()
            cur = await db.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
            return await cur.fetchone()


async def get_all_users():
    return await _fetchall("SELECT user_id FROM users")


# ── Balance ────────────────────────────────────────────────────────────────

async def get_balance(user_id: int) -> float:
    row = await _fetchone("SELECT amount FROM balances WHERE user_id=$1", user_id)
    return float(row["amount"]) if row else 0.0


async def update_balance(user_id: int, delta: float, tx_type: str, description: str):
    if USE_PG:
        pool = await _pg_pool()
        async with pool.acquire() as conn:
            await conn.execute("UPDATE balances SET amount=amount+$1,updated_at=NOW() WHERE user_id=$2", delta, user_id)
            await conn.execute("INSERT INTO transactions(user_id,amount,type,description) VALUES($1,$2,$3,$4)", user_id, delta, tx_type, description)
    else:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("UPDATE balances SET amount=amount+?,updated_at=datetime('now') WHERE user_id=?", (delta, user_id))
            await db.execute("INSERT INTO transactions(user_id,amount,type,description) VALUES(?,?,?,?)", (user_id, delta, tx_type, description))
            await db.commit()


async def set_balance(user_id: int, amount: float):
    if USE_PG:
        await _execute("UPDATE balances SET amount=$1,updated_at=NOW() WHERE user_id=$2", amount, user_id)
    else:
        await _execute("UPDATE balances SET amount=?,updated_at=datetime('now') WHERE user_id=?", amount, user_id)


# ── Work logs ──────────────────────────────────────────────────────────────

async def start_work(user_id: int, work_type: str) -> int:
    if USE_PG:
        return await _insert_returning_id("INSERT INTO work_logs(user_id,work_type,started_at) VALUES($1,$2,NOW())", user_id, work_type)
    else:
        return await _insert_returning_id("INSERT INTO work_logs(user_id,work_type,started_at) VALUES(?,?,datetime('now'))", user_id, work_type)


async def end_work(log_id: int, earned: float):
    if USE_PG:
        await _execute("UPDATE work_logs SET ended_at=NOW(),earned=$1,status='completed' WHERE id=$2", earned, log_id)
    else:
        await _execute("UPDATE work_logs SET ended_at=datetime('now'),earned=?,status='completed' WHERE id=?", earned, log_id)


async def get_active_work(user_id: int, work_type: str):
    return await _fetchone("SELECT * FROM work_logs WHERE user_id=$1 AND work_type=$2 AND status='active'", user_id, work_type)


# ── Service logs ───────────────────────────────────────────────────────────

async def start_service(user_id: int, service_type: str) -> int:
    if USE_PG:
        return await _insert_returning_id("INSERT INTO service_logs(user_id,service_type,started_at) VALUES($1,$2,NOW())", user_id, service_type)
    else:
        return await _insert_returning_id("INSERT INTO service_logs(user_id,service_type,started_at) VALUES(?,?,datetime('now'))", user_id, service_type)


async def end_service(log_id: int, cost: float):
    if USE_PG:
        await _execute("UPDATE service_logs SET ended_at=NOW(),cost=$1 WHERE id=$2", cost, log_id)
    else:
        await _execute("UPDATE service_logs SET ended_at=datetime('now'),cost=? WHERE id=?", cost, log_id)


async def get_active_service(user_id: int, service_type: str):
    return await _fetchone("SELECT * FROM service_logs WHERE user_id=$1 AND service_type=$2 AND ended_at IS NULL", user_id, service_type)


# ── Photo queue ────────────────────────────────────────────────────────────

async def add_photo_queue(user_id: int, file_id: str, work_type: str, description: str) -> int:
    return await _insert_returning_id("INSERT INTO photo_queue(user_id,file_id,work_type,description) VALUES($1,$2,$3,$4)", user_id, file_id, work_type, description)


async def get_pending_photos():
    return await _fetchall(
        "SELECT pq.*, u.full_name FROM photo_queue pq JOIN users u ON pq.user_id=u.user_id WHERE pq.status='pending' ORDER BY pq.created_at"
    )


async def update_photo_status(photo_id: int, status: str):
    await _execute("UPDATE photo_queue SET status=$1 WHERE id=$2", status, photo_id)


# ── Proof queue (purchase/earn confirmations) ──────────────────────────────

async def add_proof(user_id: int, file_id: str, action_type: str, description: str) -> int:
    return await _insert_returning_id(
        "INSERT INTO proof_queue(user_id,file_id,action_type,description) VALUES($1,$2,$3,$4)",
        user_id, file_id, action_type, description
    )


async def get_pending_proofs():
    return await _fetchall(
        "SELECT pq.*, u.full_name FROM proof_queue pq JOIN users u ON pq.user_id=u.user_id WHERE pq.status='pending' ORDER BY pq.created_at"
    )


async def update_proof_status(proof_id: int, status: str):
    await _execute("UPDATE proof_queue SET status=$1 WHERE id=$2", status, proof_id)


# ── Auctions ───────────────────────────────────────────────────────────────

async def create_auction(item_name: str, description: str, start_price: float) -> int:
    return await _insert_returning_id(
        "INSERT INTO auctions(item_name,description,start_price,current_price) VALUES($1,$2,$3,$4)",
        item_name, description, start_price, start_price
    )


async def get_active_auctions():
    return await _fetchall("SELECT * FROM auctions WHERE status='active' ORDER BY created_at DESC")


async def get_auction(auction_id: int):
    return await _fetchone("SELECT * FROM auctions WHERE id=$1", auction_id)


async def place_bid(auction_id: int, user_id: int, amount: float):
    await _execute("UPDATE auctions SET current_price=$1,current_bidder=$2 WHERE id=$3", amount, user_id, auction_id)


async def close_auction(auction_id: int):
    if USE_PG:
        await _execute("UPDATE auctions SET status='closed',ended_at=NOW() WHERE id=$1", auction_id)
    else:
        await _execute("UPDATE auctions SET status='closed',ended_at=datetime('now') WHERE id=?", auction_id)


# ── Stats ──────────────────────────────────────────────────────────────────

async def get_user_stats(user_id: int):
    rows = await _fetchall(
        "SELECT amount FROM transactions WHERE user_id=$1", user_id
    )
    earned = sum(float(r["amount"]) for r in rows if float(r["amount"]) > 0)
    spent = sum(abs(float(r["amount"])) for r in rows if float(r["amount"]) < 0)
    return {"earned": earned, "spent": spent, "tx_count": len(rows)}


async def get_all_stats():
    return await _fetchall(
        "SELECT u.user_id, u.full_name, b.amount FROM users u JOIN balances b ON u.user_id=b.user_id ORDER BY b.amount DESC"
    )


async def get_user_transactions(user_id: int, limit: int = 20):
    return await _fetchall(
        "SELECT * FROM transactions WHERE user_id=$1 ORDER BY created_at DESC LIMIT $2",
        user_id, limit
    )


async def get_weekly_earnings(user_id: int) -> float:
    if USE_PG:
        rows = await _fetchall(
            "SELECT amount FROM transactions WHERE user_id=$1 AND amount>0 AND type IN ('work','work_approved') AND created_at >= NOW() - INTERVAL '7 days'",
            user_id
        )
    else:
        rows = await _fetchall(
            "SELECT amount FROM transactions WHERE user_id=$1 AND amount>0 AND type IN ('work','work_approved') AND created_at >= datetime('now','-7 days')",
            user_id
        )
    return sum(float(r["amount"]) for r in rows)


async def has_paid_income_tax_this_week(user_id: int) -> bool:
    if USE_PG:
        rows = await _fetchall(
            "SELECT id FROM transactions WHERE user_id=$1 AND type='income_tax' AND created_at >= NOW() - INTERVAL '7 days'",
            user_id
        )
    else:
        rows = await _fetchall(
            "SELECT id FROM transactions WHERE user_id=$1 AND type='income_tax' AND created_at >= datetime('now','-7 days')",
            user_id
        )
    return len(rows) > 0


# ── Admin logs ─────────────────────────────────────────────────────────────

async def log_admin_action(admin_id: int, action: str, target_user_id: int = None, details: str = ""):
    await _insert_returning_id(
        "INSERT INTO admin_logs(admin_id,action,target_user_id,details) VALUES($1,$2,$3,$4)",
        admin_id, action, target_user_id, details
    )


async def get_admin_logs(limit: int = 50):
    return await _fetchall("SELECT * FROM admin_logs ORDER BY created_at DESC LIMIT $1", limit)


# ── Penalties ──────────────────────────────────────────────────────────────

async def add_penalty(user_id: int, reason: str, amount: float):
    await _insert_returning_id(
        "INSERT INTO penalties(user_id,reason,amount) VALUES($1,$2,$3)",
        user_id, reason, amount
    )


async def get_user_penalties(user_id: int):
    return await _fetchall("SELECT * FROM penalties WHERE user_id=$1 ORDER BY created_at DESC", user_id)


# ── Groups ─────────────────────────────────────────────────────────────────

async def register_group(chat_id: int, title: str):
    if USE_PG:
        await _execute("INSERT INTO groups(chat_id,title) VALUES($1,$2) ON CONFLICT(chat_id) DO UPDATE SET title=$2", chat_id, title)
    else:
        await _execute("INSERT OR REPLACE INTO groups(chat_id,title) VALUES(?,?)", chat_id, title)


async def get_all_groups():
    return await _fetchall("SELECT * FROM groups")


async def remove_group(chat_id: int):
    await _execute("DELETE FROM groups WHERE chat_id=$1", chat_id)
