from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
import os
import shutil
from backend.database import get_db
from backend.auth import get_current_user, get_password_hash, verify_password
from backend.models import User, FestivalSettings
from backend.schemas import UserUpdate, FestivalSettingsOut
from backend.config import settings

router = APIRouter(prefix="/api/settings", tags=["Settings"])

@router.get("/festival", response_model=FestivalSettingsOut)
def get_festival_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    settings_record = db.query(FestivalSettings).first()
    if not settings_record:
        # Create a dummy blank record if it doesn't exist yet
        settings_record = FestivalSettings()
        db.add(settings_record)
        db.commit()
        db.refresh(settings_record)
    return settings_record

@router.put("/festival", response_model=FestivalSettingsOut)
async def update_festival_settings(
    fest_name: str = Form(...),
    fest_date: str = Form(...),
    logo_file: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    settings_record = db.query(FestivalSettings).first()
    if not settings_record:
        settings_record = FestivalSettings()
        db.add(settings_record)
        db.commit()
        db.refresh(settings_record)
        
    settings_record.fest_name = fest_name
    settings_record.fest_date = fest_date
    
    if logo_file:
        # Delete old logo if exists
        if settings_record.fest_logo:
            old_filename = settings_record.fest_logo.replace("/uploads/", "")
            old_path = os.path.join(settings.UPLOAD_DIR, old_filename)
            if os.path.exists(old_path):
                try:
                    os.remove(old_path)
                except Exception:
                    pass
                    
        # Save new logo
        file_ext = os.path.splitext(logo_file.filename)[1]
        filename = f"fest_logo{file_ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(logo_file.file, buffer)
            
        settings_record.fest_logo = f"/uploads/{filename}"
        
    db.commit()
    db.refresh(settings_record)
    return settings_record

@router.put("/profile")
def update_profile(
    profile_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify current password if changing password or username
    if profile_data.current_password:
        if not verify_password(profile_data.current_password, current_user.hashed_password):
            raise HTTPException(status_code=400, detail="Invalid current password")
            
        if profile_data.new_password:
            current_user.hashed_password = get_password_hash(profile_data.new_password)
            
        if profile_data.username and profile_data.username != current_user.username:
            # Check unique username
            existing = db.query(User).filter(User.username == profile_data.username).first()
            if existing:
                raise HTTPException(status_code=400, detail="Username already taken")
            current_user.username = profile_data.username
            
        db.commit()
        db.refresh(current_user)
        return {"message": "Profile updated successfully"}
    else:
        raise HTTPException(
            status_code=400, 
            detail="Current password is required to update credentials"
        )
