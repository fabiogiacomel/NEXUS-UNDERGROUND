from backend.app.database import engine
from sqlalchemy import inspect

def verify():
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"DB File: {engine.url}")
    print(f"Tables: {tables}")
    
    if "operatives" not in tables:
        print("CRITICAL: operatives table MISSING!")
    else:
        print("OK: operatives table exists.")

if __name__ == "__main__":
    verify()
