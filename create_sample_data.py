"""Creates fictional sample data for the knowledge base. Run from the project folder."""
from pathlib import Path


def incident(num, title, component, error, symptoms, cause, fix, prevention):
    return (f"Incident ID: INC-{num}\nTitle: {title}\nComponent: {component}\n\n"
            f"Error message:\n{error}\n\nSymptoms:\n{symptoms}\n\n"
            f"Root cause:\n{cause}\n\nResolution:\n{fix}\n\nPrevention:\n{prevention}\n")


FILES = {
    "incident_reports/INC-001_db_pool_exhausted.txt": incident(
        "001", "Product page slow due to database connection pool exhaustion", "Catalog service (Python, PostgreSQL)",
        "TimeoutError: QueuePool limit of size 5 overflow 10 reached, connection timed out",
        "Product pages took over 30 seconds to load during a sale.",
        "A function opened database sessions and did not close them when an exception occurred.",
        "Used a context manager so every session is closed. Restarted the service.",
        "Monitor active connections and review session handling in code reviews."),
    "incident_reports/INC-002_payment_api_timeout.txt": incident(
        "002", "Checkout failures from payment gateway timeouts", "Checkout service",
        "requests.exceptions.ReadTimeout: Read timed out. (read timeout=2)",
        "Some customers could not complete payment.",
        "The client timeout was shorter than the gateway's response time at peak load.",
        "Raised the timeout to 10 seconds and added retries using idempotency keys.",
        "Track gateway latency and alert when it rises."),
    "incident_reports/INC-003_memory_leak.txt": incident(
        "003", "Worker process killed for using too much memory", "Report generation worker",
        "Worker killed: out of memory (exit code 137)",
        "Memory grew steadily until the worker restarted every few hours.",
        "Generated reports were kept in a global cache that had no size limit.",
        "Replaced the cache with a size-limited LRU cache.",
        "Alert on steady memory growth."),
    "incident_reports/INC-004_null_user_profile.txt": incident(
        "004", "Login crash for new users", "Authentication service",
        "AttributeError: 'NoneType' object has no attribute 'preferences'",
        "Newly registered users saw a server error after logging in.",
        "The code assumed every user had a profile record, but it was created later by a background job.",
        "Added a missing-profile check and created a default profile at registration.",
        "Add tests for brand-new accounts."),
    "incident_reports/INC-005_disk_full.txt": incident(
        "005", "Uploads failing because the disk was full", "File upload service",
        "OSError: [Errno 28] No space left on device",
        "All file uploads failed.",
        "Log files were never rotated and filled the disk.",
        "Deleted old logs and enabled log rotation.",
        "Alert when disk usage passes 80 percent."),
    "error_logs/catalog_service.log": (
        "2026-03-14 18:02:11 WARNING catalog db pool usage 15/15\n"
        "2026-03-14 18:02:41 ERROR catalog TimeoutError: QueuePool limit of size 5 overflow 10 reached\n"
        "2026-03-14 18:02:41 ERROR catalog GET /products/42 returned 500 after 30012 ms\n"),
    "error_logs/checkout_service.log": (
        "2026-05-02 12:15:07 ERROR checkout requests.exceptions.ReadTimeout: Read timed out. (read timeout=2)\n"
        "2026-05-02 12:15:07 ERROR checkout order 1001 payment status unknown\n"),
    "debugging_guidelines/database_connections.txt": (
        "Debugging database connection errors\n\n1. Check that the database is reachable.\n"
        "2. Compare active connections with the pool limit.\n3. Confirm sessions are closed, including on errors.\n"
        "4. Look for slow queries holding connections.\n5. Increase pool size only after finding why connections are held.\n"),
    "debugging_guidelines/api_timeouts.txt": (
        "Debugging API timeouts\n\n1. Note whether it is a connect timeout or a read timeout.\n"
        "2. Check the other service's latency and status.\n3. Compare the client timeout with normal response times.\n"
        "4. Retry only operations that are safe to repeat.\n"),
}

for name, text in FILES.items():
    path = Path("data") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        print("Skipped (already exists):", path)
        continue
    path.write_text(text, encoding="utf-8")
    print("Created:", path)