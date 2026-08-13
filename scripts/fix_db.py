import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import models, database
from app.main import seed_initial_data

db = database.SessionLocal()
try:
    print("Deleting old auto and cab contacts...")
    db.query(models.AutoContact).delete()
    db.query(models.CabDriver).delete()
    db.commit()
    print("Re-seeding initial data...")
    seed_initial_data()
    print("Database seeding completed.")
except Exception as e:
    print(f"Error: {e}")
finally:
    db.close()
