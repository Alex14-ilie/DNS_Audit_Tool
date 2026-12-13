import sqlite3

database_name = "dns.db"
reference_servers = [
    ("8.8.8.8", "Google"),
    ("1.1.1.1", "Cloudflare"),
    ("9.9.9.9", "Quad9"),
    ("94.140.14.14", "AdGuard"),
]


def connect_to_db():
    con = sqlite3.connect(database_name)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute("PRAGMA foreign_keys=ON;")
    return con


def close_db(con):
    con.close()


def init_db():
    with connect_to_db() as con:
        cur = con.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS servers(
                        id_server INTEGER PRIMARY KEY AUTOINCREMENT,
                        ip TEXT UNIQUE NOT NULL,
                        region TEXT NOT NULL,
                        is_reference INTEGER NOT NULL DEFAULT 0)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS test_results(
                        id_test INTEGER PRIMARY KEY AUTOINCREMENT,
                        id_server INTEGER NOT NULL,
                        tested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        is_online INTEGER NOT NULL,
                        avg_latency_ms REAL,
                        avg_jitter_ms REAL,
                        max_jitter_ms REAL,
                        ad_block INTEGER,
                        hijack INTEGER,
                        dnssec_valid INTEGER,
                        tcp_port_53 INTEGER,
                        FOREIGN KEY(id_server) REFERENCES servers(id_server) ON DELETE CASCADE)""")
    close_db(con)
    for ip, region in reference_servers:
        add_server(ip, region, is_reference=True)


def add_server(ip, region, is_reference=False):
    with connect_to_db() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT OR IGNORE INTO servers (ip, region, is_reference) VALUES (?, ?, ?)",
            (ip, region, int(is_reference)),
        )
        cur.execute("SELECT id_server FROM servers WHERE ip = ?", (ip,))
        row = cur.fetchone()
        id_server = row["id_server"]
    close_db(con)
    return id_server


def add_test_result(
    id_server,
    is_online,
    avg_latency_ms=None,
    avg_jitter_ms=None,
    max_jitter_ms=None,
    ad_block=None,
    hijack=None,
    dnssec_valid=None,
    tcp_port_53=None,
):
    with connect_to_db() as con:
        cur = con.cursor()
        cur.execute(
            """INSERT INTO test_results(
                id_server, is_online, avg_latency_ms, avg_jitter_ms, max_jitter_ms,
                ad_block, hijack, dnssec_valid, tcp_port_53
            ) VALUES(?,?,?,?,?,?,?,?,?)""",
            (
                id_server,
                int(is_online),
                avg_latency_ms,
                avg_jitter_ms,
                max_jitter_ms,
                int(ad_block) if ad_block is not None else None, # face conversie automat la null
                int(hijack) if hijack is not None else None,
                int(dnssec_valid) if dnssec_valid is not None else None,
                int(tcp_port_53) if tcp_port_53 is not None else None,
            ),
        )
        test_id = cur.lastrowid
    close_db(con)
    return test_id


def get_all_servers(is_reference=None):
    with connect_to_db() as con:
        cur = con.cursor()
        query = "SELECT * FROM servers"
        params = ()
        if is_reference is not None:
            query += " WHERE is_reference = ?"
            params = (int(is_reference),)
        cur.execute(query, params)
        rows = cur.fetchall()
        output = [dict(row) for row in rows]
    close_db(con)
    return output


def get_results_with_servers(region=None, only_reference=False):
    query = """SELECT s.id_server, s.ip, s.region, s.is_reference,
                      t.id_test, t.tested_at, t.is_online, t.avg_latency_ms,
                      t.avg_jitter_ms, t.max_jitter_ms, t.ad_block, t.hijack,
                      t.dnssec_valid, t.tcp_port_53
               FROM test_results t JOIN servers s USING(id_server)"""
    conditions = []
    params = []

    if region is not None:
        conditions.append("s.region = ? COLLATE NOCASE")
        params.append(region)
    if only_reference:
        conditions.append("s.is_reference = 1")

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY t.tested_at DESC, t.avg_latency_ms ASC"

    with connect_to_db() as con:
        cur = con.cursor()
        cur.execute(query, tuple(params))
        rows = cur.fetchall()
        output = [dict(row) for row in rows]
    close_db(con)
    return output


def delete_server(id_server):
    with connect_to_db() as con:
        cur = con.cursor()
        cur.execute("DELETE FROM servers WHERE id_server = ?", (id_server,))
    close_db(con)


if __name__ == "__main__":
    init_db()
    print("Servere de referinta initializate:", get_all_servers(is_reference=True))


