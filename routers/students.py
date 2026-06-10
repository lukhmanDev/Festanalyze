from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.database import get_db
from backend.auth import get_current_user
from backend.models import User, Student, Team
from backend.schemas import StudentCreate, StudentUpdate, StudentOut

router = APIRouter(prefix="/api/students", tags=["Students"])

@router.get("", response_model=List[StudentOut])
def get_students(
    search: Optional[str] = None,
    team_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Student).outerjoin(Team)
    
    if team_id is not None:
        query = query.filter(Student.team_id == team_id)
        
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Student.name.like(search_filter)) |
            (Student.admission_number.like(search_filter)) |
            (Student.class_name.like(search_filter)) |
            (Student.email.like(search_filter)) |
            (Student.mobile.like(search_filter))
        )
        
    students = query.all()
    
    # Map to schemas and fill team_name
    result = []
    for s in students:
        result.append(
            StudentOut(
                id=s.id,
                name=s.name,
                admission_number=s.admission_number,
                team_id=s.team_id,
                class_name=s.class_name,
                mobile=s.mobile,
                email=s.email,
                created_at=s.created_at,
                team_name=s.team.name if s.team else "No Team"
            )
        )
    return result

@router.get("/{student_id}", response_model=StudentOut)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    s = db.query(Student).filter(Student.id == student_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Student not found")
        
    return StudentOut(
        id=s.id,
        name=s.name,
        admission_number=s.admission_number,
        team_id=s.team_id,
        class_name=s.class_name,
        mobile=s.mobile,
        email=s.email,
        created_at=s.created_at,
        team_name=s.team.name if s.team else "No Team"
    )

@router.post("", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify team exists
    team = db.query(Team).filter(Team.id == student_data.team_id).first()
    if not team:
        raise HTTPException(status_code=400, detail="Team does not exist")
        
    # Check admission number uniqueness
    existing_admission = db.query(Student).filter(Student.admission_number == student_data.admission_number).first()
    if existing_admission:
        raise HTTPException(status_code=400, detail="Admission number already registered")
        
    db_student = Student(
        name=student_data.name,
        admission_number=student_data.admission_number,
        team_id=student_data.team_id,
        class_name=student_data.class_name,
        mobile=student_data.mobile,
        email=student_data.email
    )
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    
    return StudentOut(
        id=db_student.id,
        name=db_student.name,
        admission_number=db_student.admission_number,
        team_id=db_student.team_id,
        class_name=db_student.class_name,
        mobile=db_student.mobile,
        email=db_student.email,
        created_at=db_student.created_at,
        team_name=team.name
    )

@router.put("/{student_id}", response_model=StudentOut)
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    if student_data.team_id is not None:
        team = db.query(Team).filter(Team.id == student_data.team_id).first()
        if not team:
            raise HTTPException(status_code=400, detail="Team does not exist")
        db_student.team_id = student_data.team_id
        
    if student_data.admission_number is not None and student_data.admission_number != db_student.admission_number:
        existing = db.query(Student).filter(Student.admission_number == student_data.admission_number).first()
        if existing:
            raise HTTPException(status_code=400, detail="Admission number already registered")
        db_student.admission_number = student_data.admission_number
        
    if student_data.name is not None:
        db_student.name = student_data.name
    if student_data.class_name is not None:
        db_student.class_name = student_data.class_name
    if student_data.mobile is not None:
        db_student.mobile = student_data.mobile
    if student_data.email is not None:
        db_student.email = student_data.email
        
    db.commit()
    db.refresh(db_student)
    
    return StudentOut(
        id=db_student.id,
        name=db_student.name,
        admission_number=db_student.admission_number,
        team_id=db_student.team_id,
        class_name=db_student.class_name,
        mobile=db_student.mobile,
        email=db_student.email,
        created_at=db_student.created_at,
        team_name=db_student.team.name if db_student.team else "No Team"
    )

@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    db.delete(db_student)
    db.commit()
    return {"message": "Student deleted successfully"}
