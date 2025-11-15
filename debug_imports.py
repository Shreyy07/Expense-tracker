import time, sys
print("DEBUG: start", flush=True)
t0 = time.time()
print("DEBUG: importing mysql.connector...", flush=True)
try:
    import mysql.connector
    print("DEBUG: mysql.connector imported in", time.time() - t0, "s", flush=True)
except Exception as e:
    print("DEBUG: mysql.connector import FAILED:", repr(e), flush=True)
t1 = time.time()
print("DEBUG: importing server module (won't run server)...", flush=True)
try:
    import importlib
    importlib.import_module("server")
    print("DEBUG: server module imported in", time.time() - t1, "s", flush=True)
except Exception as e:
    print("DEBUG: server import FAILED:", repr(e), flush=True)
print("DEBUG: done", flush=True)
