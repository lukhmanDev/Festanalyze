from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.auth import verify_password, create_access_token, get_current_user
from backend.models import User, FestivalSettings
from backend.schemas import UserLogin, Token, FestivalSettingsOut
import os
import shutil
from backend.config import settings

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/login")
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == login_data.username).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Generate token
    access_token = create_access_token(data={"sub": user.username, "role": user.role})
    
    # Check if first-time setup is required
    settings_record = db.query(FestivalSettings).first()
    setup_required = True
    if settings_record:
        if (settings_record.fest_name and 
            settings_record.fest_date and 
            settings_record.fest_logo):
            setup_required = False
            
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": user.username,
        "role": user.role,
        "setup_required": setup_required
    }

@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role,
        "created_at": current_user.created_at
    }

@router.get("/setup-status")
def get_setup_status(db: Session = Depends(get_db)):
    settings_record = db.query(FestivalSettings).first()
    if not settings_record:
        return {"setup_required": True, "settings": None}
    
    setup_required = (
        not settings_record.fest_name or 
        not settings_record.fest_date or 
        not settings_record.fest_logo
    )
    
    return {
        "setup_required": setup_required,
        "settings": {
            "id": settings_record.id,
            "fest_name": settings_record.fest_name,
            "fest_date": settings_record.fest_date,
            "fest_logo": settings_record.fest_logo
        }
    }

@router.post("/setup")
async def save_setup(
    fest_name: str = Form(...),
    fest_date: str = Form(...),
    logo_file: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Retrieve existing settings or create new one
    settings_record = db.query(FestivalSettings).first()
    if not settings_record:
        settings_record = FestivalSettings()
        db.add(settings_record)
        db.commit()
        db.refresh(settings_record)
    
    settings_record.fest_name = fest_name
    settings_record.fest_date = fest_date
    
    if logo_file:
        # Save file to uploads folder
        file_ext = os.path.splitext(logo_file.filename)[1]
        filename = f"fest_logo{file_ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(logo_file.file, buffer)
            
        settings_record.fest_logo = f"/uploads/{filename}"
        
    db.commit()
    db.refresh(settings_record)
    
    return {
        "message": "Festival settings saved successfully",
        "settings": {
            "fest_name": settings_record.fest_name,
            "fest_date": settings_record.fest_date,
            "fest_logo": settings_record.fest_logo
        }
    }
