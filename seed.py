from backend.database import SessionLocal, engine, Base
from backend.models import User, FestivalSettings
from backend.auth import get_password_hash

def seed_database():
    # Make sure all tables are created
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if default admin exists
        admin_user = db.query(User).filter(User.username == "admin").first()
        if not admin_user:
            print("Seeding default administrator account...")
            hashed_pwd = get_password_hash("adminpassword")
            admin_user = User(
                username="admin",
                hashed_password=hashed_pwd,
                role="admin"
            )
            db.add(admin_user)
            db.commit()
            print("Admin user created successfully (username: 'admin', password: 'adminpassword').")
        else:
            print("Admin user already exists.")
            
        # Seed default blank festival settings if empty
        settings_record = db.query(FestivalSettings).first()
        if not settings_record:
            print("Seeding initial blank festival settings...")
            settings_record = FestivalSettings(
                fest_name=None,
                fest_date=None,
                fest_logo=None
            )
            db.add(settings_record)
            db.commit()
            print("Initial blank festival settings seeded.")
        else:
            print("Festival settings record already exists.")
            
        print("Database seeding completed.")
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
