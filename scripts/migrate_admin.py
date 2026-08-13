import os
import sys

# Add backend directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'backend', 'app')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'backend')))

from backend.app.database import SessionLocal
from backend.app.models import User
from backend.app.main import hash_password

def migrate_admin():
    db = SessionLocal()
    try:
        # Find old admin if it exists
        old_admin = db.query(User).filter(User.roll_number == "admin").first()
        
        target_roll = "waseemirfansyed2gmail.com" 
        
        # Check if target already exists
        new_admin = db.query(User).filter(User.roll_number == target_roll).first()
        
        hashed_pw = hash_password("Sirmv@123")
        
        if old_admin and not new_admin:
            # Update the old admin
            old_admin.roll_number = target_roll
            old_admin.password = hashed_pw
            old_admin.college_mail_id = "waseemirfansyed2@gmail.com" 
            old_admin.full_name = "Waseem Irfan"
            db.commit()
            print(f"Migrated old admin to {target_roll}")
        elif new_admin:
            new_admin.password = hashed_pw
            new_admin.is_admin = True
            db.commit()
            print(f"Updated existing user {target_roll} to admin")
            if old_admin:
                db.delete(old_admin)
                db.commit()
                print("Deleted old admin record")
        else:
            # Create new admin
            admin_user = User(
                roll_number=target_roll,
                password=hashed_pw,
                full_name="Waseem Irfan",
                score=100,
                is_admin=True,
                user_type="staff",
                phone_number="+91 90000 00000",
                college_mail_id="waseemirfansyed2@gmail.com"
            )
            db.add(admin_user)
            db.commit()
            print(f"Created new admin {target_roll}")
            
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    migrate_admin()
