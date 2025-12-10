import traceback
import os

# Respect DATABASE_URL if set
os.environ.setdefault("DATABASE_URL", os.getenv("DATABASE_URL", "sqlite:///./local_dev.db"))

try:
    from app.core.database import Base, engine
    print("Engine URL:", engine.url)
    print("Running Base.metadata.create_all...")
    Base.metadata.create_all(bind=engine)
    print("\nSUCCESS: create_all finished without errors.")
except Exception as e:
    print("\nERROR: create_all crashed. Full traceback:\n")
    traceback.print_exc()
    print("\nString error:", str(e))
