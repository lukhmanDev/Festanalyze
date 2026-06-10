from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from backend.database import get_db
from backend.auth import get_current_user
from backend.models import User, Team, Student
from backend.schemas import TeamCreate, TeamUpdate, TeamOut

router = APIRouter(prefix="/api/teams", tags=["Teams"])

@router.get("", response_model=List[TeamOut])
def get_teams(
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Base query combining Team and count of Students
    query = db.query(Team)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Team.name.like(search_filter)) |
            (Team.code.like(search_filter)) |
            (Team.leader.like(search_filter))
        )
        
    teams = query.all()
    
    # Calculate student count for each team
    result = []
    for team in teams:
        student_count = db.query(Student).filter(Student.team_id == team.id).count()
        team_out = TeamOut(
            id=team.id,
            name=team.name,
            code=team.code,
            leader=team.leader,
            description=team.description,
            created_at=team.created_at,
            student_count=student_count
        )
        result.append(team_out)
        
    return result

@router.get("/{team_id}", response_model=TeamOut)
def get_team(
    team_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    student_count = db.query(Student).filter(Student.team_id == team.id).count()
    return TeamOut(
        id=team.id,
        name=team.name,
        code=team.code,
        leader=team.leader,
        description=team.description,
        created_at=team.created_at,
        student_count=student_count
    )

@router.post("", response_model=TeamOut, status_code=status.HTTP_201_CREATED)
def create_team(
    team_data: TeamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check uniqueness of name and code
    existing_name = db.query(Team).filter(Team.name == team_data.name).first()
    if existing_name:
        raise HTTPException(status_code=400, detail="Team name already exists")
        
    existing_code = db.query(Team).filter(Team.code == team_data.code).first()
    if existing_code:
        raise HTTPException(status_code=400, detail="Team code already exists")
        
    db_team = Team(
        name=team_data.name,
        code=team_data.code,
        leader=team_data.leader,
        description=team_data.description
    )
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    
    return TeamOut(
        id=db_team.id,
        name=db_team.name,
        code=db_team.code,
        leader=db_team.leader,
        description=db_team.description,
        created_at=db_team.created_at,
        student_count=0
    )

@router.put("/{team_id}", response_model=TeamOut)
def update_team(
    team_id: int,
    team_data: TeamUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_team = db.query(Team).filter(Team.id == team_id).first()
    if not db_team:
        raise HTTPException(status_code=404, detail="Team not found")
        
    # Check name uniqueness if updated
    if team_data.name and team_data.name != db_team.name:
        existing = db.query(Team).filter(Team.name == team_data.name).first()
        if existing:
            raise HTTPException(status_code=400, detail="Team name already exists")
        db_team.name = team_data.name
            
    # Check code uniqueness if updated
    if team_data.code and team_data.code != db_team.code:
        existing = db.query(Team).filter(Team.code == team_data.code).first()
        if existing:
            raise HTTPException(status_code=400, detail="Team code already exists")
        db_team.code = team_data.code

    if team_data.leader is not None:
        db_team.leader = team_data.leader
    if team_data.description is not None:
        db_team.description = team_data.description
        
    db.commit()
    db.refresh(db_team)
    
    student_count = db.query(Student).filter(Student.team_id == db_team.id).count()
    return TeamOut(
        id=db_team.id,
        name=db_team.name,
        code=db_team.code,
        leader=db_team.leader,
        description=db_team.description,
        created_at=db_team.created_at,
        student_count=student_count
    )

@router.delete("/{team_id}")
def delete_team(
    team_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_team = db.query(Team).filter(Team.id == team_id).first()
    if not db_team:
        raise HTTPException(status_code=404, detail="Team not found")
        
    db.delete(db_team)
    db.commit()
    return {"message": "Team and associated students deleted successfully"}
