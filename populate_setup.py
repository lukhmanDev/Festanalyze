from backend.database import SessionLocal, engine, Base
from backend.models import User, FestivalSettings, Team, Official, Student
import datetime

def populate_mock_data():
    db = SessionLocal()
    try:
        # 1. Update Festival Settings
        settings_record = db.query(FestivalSettings).first()
        if not settings_record:
            settings_record = FestivalSettings()
            db.add(settings_record)
        settings_record.fest_name = "FestAnalyze Alpha"
        settings_record.fest_date = "October 15-18, 2026"
        settings_record.fest_logo = "/uploads/fest_logo.png"
        db.commit()
        print("Festival settings seeded successfully.")

        # 2. Seed Mock Teams
        mock_teams = [
            {"name": "Team Phoenix", "code": "PHX", "leader": "Jane Doe", "description": "Fierce competitors in robotics and logic."},
            {"name": "Team Kraken", "code": "KRK", "leader": "John Smith", "description": "Sub-aquatic automation and marine engineering division."},
            {"name": "Team Aurora", "code": "AUR", "leader": "Dr. Alice Vance", "description": "Atmospheric data sensing and light art design group."}
        ]
        
        teams_map = {}
        for t in mock_teams:
            existing = db.query(Team).filter(Team.code == t["code"]).first()
            if not existing:
                team = Team(name=t["name"], code=t["code"], leader=t["leader"], description=t["description"])
                db.add(team)
                db.commit()
                db.refresh(team)
                teams_map[t["code"]] = team.id
                print(f"Created Team: {t['name']}")
            else:
                teams_map[t["code"]] = existing.id

        # 3. Seed Mock Officials
        mock_officials = [
            {"name": "Dr. Alice Vance", "designation": "Festival Technical Chair", "department": "Information Technology", "mobile": "+1 (555) 902-1845", "email": "alice.vance@festanalyze.com", "photo_path": None},
            {"name": "Robert Downey", "designation": "Creative Events Lead", "department": "Fine Arts", "mobile": "+1 (555) 238-9844", "email": "robert.d@festanalyze.com", "photo_path": None},
            {"name": "Sarah Connor", "designation": "Security Coordinator", "department": "Public Relations", "mobile": "+1 (555) 891-3829", "email": "s.connor@festanalyze.com", "photo_path": None}
        ]
        for o in mock_officials:
            existing = db.query(Official).filter(Official.email == o["email"]).first()
            if not existing:
                official = Official(
                    name=o["name"], 
                    designation=o["designation"], 
                    department=o["department"],
                    mobile=o["mobile"], 
                    email=o["email"],
                    photo_path=o["photo_path"]
                )
                db.add(official)
                db.commit()
                print(f"Created Official: {o['name']}")

        # 4. Seed Mock Students
        mock_students = [
            # Team Phoenix
            {"name": "Liam Smith", "admission_number": "ADM-2026-001", "team_code": "PHX", "class_name": "BSCS-3A", "mobile": "+1 (555) 102-3941", "email": "liam.smith@student.com", "days_ago": 4},
            {"name": "Emma Watson", "admission_number": "ADM-2026-002", "team_code": "PHX", "class_name": "BSCS-3A", "mobile": "+1 (555) 293-8104", "email": "emma.w@student.com", "days_ago": 3},
            # Team Kraken
            {"name": "Bruce Wayne", "admission_number": "ADM-2026-003", "team_code": "KRK", "class_name": "BSEE-4B", "mobile": "+1 (555) 902-1188", "email": "bruce@waynecorp.com", "days_ago": 2},
            {"name": "Clark Kent", "admission_number": "ADM-2026-004", "team_code": "KRK", "class_name": "BSJ-2C", "mobile": "+1 (555) 872-3841", "email": "clark.kent@dailyplanet.com", "days_ago": 2},
            # Team Aurora
            {"name": "Diana Prince", "admission_number": "ADM-2026-005", "team_code": "AUR", "class_name": "BSHI-1A", "mobile": "+1 (555) 761-0029", "email": "diana.p@student.com", "days_ago": 1}
        ]

        for s in mock_students:
            existing = db.query(Student).filter(Student.admission_number == s["admission_number"]).first()
            if not existing:
                # Calculate registration date based on days_ago to feed the growth chart
                reg_date = datetime.datetime.utcnow() - datetime.timedelta(days=s["days_ago"])
                student = Student(
                    name=s["name"],
                    admission_number=s["admission_number"],
                    team_id=teams_map[s["team_code"]],
                    class_name=s["class_name"],
                    mobile=s["mobile"],
                    email=s["email"],
                    created_at=reg_date
                )
                db.add(student)
                db.commit()
                print(f"Created Student: {s['name']}")

        print("Database seeded with mock logs successfully.")

    except Exception as e:
        print(f"Error seeding mock data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    populate_mock_data()
