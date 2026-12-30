from langchain_community.vectorstores import FAISS

from src.document_loader import load_folder
from src.embeddings import get_embeddings
from src.retriever import retrieve
from src.text_splitter import split_documents

DB = {"INC-001_db_pool_exhausted.txt", "database_connections.txt", "catalog_service.log"}
PAY = {"INC-002_payment_api_timeout.txt", "checkout_service.log", "api_timeouts.txt"}
MEM = {"INC-003_memory_leak.txt"}
LOGIN = {"INC-004_null_user_profile.txt"}
DISK = {"INC-005_disk_full.txt"}
NONE = set()  # nothing should be retrieved

CASES = [
    ("QueuePool limit of size 5 overflow 10 reached", DB),
    ("Cannot get a database connection, all are busy", DB),
    ("Product pages are very slow during a sale", DB),
    ("requests.exceptions.ReadTimeout: Read timed out", PAY),
    ("Customers cannot complete payment at checkout", PAY),
    ("Calls to an external service give up too early", PAY),
    ("Process exited with code 137", MEM),
    ("RAM usage keeps climbing until the service restarts", MEM),
    ("Worker was killed for using too much memory", MEM),
    ("'NoneType' object has no attribute 'preferences'", LOGIN),
    ("New users get a server error after signing in", LOGIN),
    ("Crash because the user profile is missing", LOGIN),
    ("OSError Errno 28 No space left on device", DISK),
    ("File uploads are all failing, the drive is full", DISK),
    ("Server logs have filled up all the storage", DISK),
    ("CSS button is not centered on mobile", NONE),
    ("SSL certificate has expired", NONE),
    ("Git merge conflict in package.json", NONE),
    ("Android app build fails with a Gradle version error", NONE),
    ("How to bake a chocolate cake", NONE),
]

# Use only the sample files, so saved or uploaded files do not change the score.
docs = [d for d in load_folder("data") if d.metadata["category"] not in {"uploads", "resolved"}]
store = FAISS.from_documents(split_documents(docs), get_embeddings())

top1 = top3 = rejected = 0
for query, expected in CASES:
    found = [doc.metadata["source"] for doc, _ in retrieve(query, store=store)]
    if expected:
        first_ok = bool(found) and found[0] in expected
        any_ok = bool(expected & set(found))
        top1 += first_ok
        top3 += any_ok
        passed = any_ok
    else:
        passed = not found
        rejected += passed
    print(f"{'PASS' if passed else 'FAIL'}  {query}  ->  {found}")

related = sum(1 for _, expected in CASES if expected)
unrelated = len(CASES) - related
print(f"\nCorrect file ranked first: {top1}/{related}")
print(f"Correct file in top 3:     {top3}/{related}")
print(f"Unrelated errors rejected: {rejected}/{unrelated}")