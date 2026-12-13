# DNS Audit Tool

A Python-based **Public DNS Performance & Security Benchmark** tool that dynamically scrapes regional public IPv4 DNS resolvers, evaluates them across performance and security metrics using `dnspython` with multithreaded execution, persists historical results in SQLite, and compares them against established reference resolvers (**Google**, **Cloudflare**, **Quad9**, **AdGuard**).

---

## Features

- **Dynamic Regional Scraping (`public-dns.info`):** Automatically fetches available countries/regions and extracts IPv4 open resolvers on demand using `requests` and `BeautifulSoup`.
- **Reference Resolver Baseline:** Benchmarks scraped regional servers independently from built-in reference DNS servers (`8.8.8.8`, `1.1.1.1`, `9.9.9.9`, `94.140.14.14`) to avoid redundant runs while enabling side-by-side comparison.
- **Multithreaded Execution:** Uses `concurrent.futures.ThreadPoolExecutor` (`as_completed`) to probe up to 10 DNS servers concurrently while writing results safely from a single thread into SQLite.
- **5-Point Performance & Security Audit:** Evaluates latency, jitter, ad-blocking, NXDOMAIN hijacking, DNSSEC validation, and TCP/53 protocol compliance.
- **SQLite Persistence:** Normalized relational schema (`servers` & `test_results` with `FOREIGN KEY ... ON DELETE CASCADE`) preserving full test history over time.
- **Dual Interface (CLI & Desktop GUI):**
  - `main.py` — lightweight interactive console interface.
  - `app.py` — dark-themed **PySide6** desktop GUI with non-blocking `QThread` workers, live activity log, sortable/filterable results table, embedded **Matplotlib** comparison charts, bulk server management, and CSV export.

---

## Audit Tests

| Test | Description | Methodology |
| :--- | :--- | :--- |
| **Latency & Jitter** | Measures round-trip resolution speed and stability (`avg_latency_ms`, `avg_jitter_ms`, `max_jitter_ms`). | Queries 6 popular domains across 2 passes (pass 1 warms up the resolver cache; pass 2 records RTT). Marks server offline after 3 consecutive failures. |
| **Ad-Blocking** | Detects DNS-level ad & tracker filtering. | Queries known ad domains (`static.criteo.net`, `ad.doubleclick.net`, `pagead2.googlesyndication.com`) and checks for `0.0.0.0`, `127.x.x.x`, `NXDOMAIN`, `NoAnswer`, or `REFUSED`. |
| **NXDOMAIN Hijacking** | Checks whether the resolver honestly reports nonexistent domains instead of redirecting traffic. | Queries a randomly generated nonexistent `.com` domain; expects `NXDOMAIN` (`False` = honest, `True` = hijacking detected). |
| **DNSSEC Validation** | Verifies cryptographic signature validation (protection against DNS spoofing / cache poisoning). | Dual control: positive check for `NOERROR` + `AD` (Authenticated Data) flag on a signed domain, followed by negative check expecting `SERVFAIL` on `dnssec-failed.org`. |
| **TCP Port 53** | Verifies RFC protocol compliance over TCP (required for large responses / DNSSEC). | Performs an `A` record lookup explicitly over TCP (`tcp=True`). |

---

## Project Structure

```text
.
├── scraper.py      # Scrapes regions & IPv4 DNS server lists from public-dns.info
├── test.py         # DNS performance & security test suite (dnspython)
├── database.py     # SQLite connection, schema initialization, CRUD & JOIN queries
├── main.py         # Multithreaded CLI application
├── app.py          # PySide6 desktop GUI + Matplotlib charts (alternative interface)
└── .gitignore
```

> **Development Note:** The core backend (`scraper.py`, `test.py`, `database.py`), database design, and multithreaded CLI (`main.py`) were designed and implemented directly as the main project architecture. The optional desktop GUI (`app.py`, built with PySide6 & Matplotlib) was developed with AI assistance on top of the existing backend modules.

---

## Database Schema (`dns.db`)

Automatically created on first run via `database.init_db()`:

- **`servers`**: `id_server (PK)`, `ip (UNIQUE)`, `region`, `is_reference`
- **`test_results`**: `id_test (PK)`, `id_server (FK -> servers, ON DELETE CASCADE)`, `tested_at`, `is_online`, `avg_latency_ms`, `avg_jitter_ms`, `max_jitter_ms`, `ad_block`, `hijack`, `dnssec_valid`, `tcp_port_53`

---

## Tech Stack

- **Language:** Python
- **Networking / DNS:** `dnspython`
- **Web Scraping:** `requests`, `beautifulsoup4`
- **Concurrency:** `concurrent.futures.ThreadPoolExecutor`, `PySide6.QtCore.QThread`
- **Database:** `sqlite3`
- **GUI & Visualization:** `PySide6` (Qt6), `matplotlib`
