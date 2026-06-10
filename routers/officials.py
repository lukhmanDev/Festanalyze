from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
from backend.database import get_db
from backend.auth import get_current_user
from backend.models import User, Official
from backend.schemas import OfficialOut
from backend.config import settings
import time

router = APIRouter(prefix="/api/officials", tags=["Officials"])

@router.get("", response_model=List[OfficialOut])
def get_officials(
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Official)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Official.name.like(search_filter)) |
            (Official.designation.like(search_filter)) |
            (Official.email.like(search_filter)) |
            (Official.department.like(search_filter)) |
            (Official.mobile.like(search_filter))
        )
        
    return query.all()

@router.get("/{official_id}", response_model=OfficialOut)
def get_official(
    official_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    official = db.query(Official).filter(Official.id == official_id).first()
    if not official:
        raise HTTPException(status_code=404, detail="Official not found")
    return official

@router.post("", response_model=OfficialOut, status_code=status.HTTP_201_CREATED)
async def create_official(
    name: str = Form(...),
    designation: str = Form(...),
    mobile: str = Form(...),
    email: str = Form(...),
    department: str = Form(...),
    photo_file: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_official = Official(
        name=name,
        designation=designation,
        mobile=mobile,
        email=email,
        department=department
    )
    
    db.add(db_official)
    db.commit()
    db.refresh(db_official)
    
    # Save photo if provided (using ID to ensure uniqueness)
    if photo_file:
        file_ext = os.path.splitext(photo_file.filename)[1]
        filename = f"official_{db_official.id}_{int(time.time())}{file_ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(photo_file.file, buffer)
            
        db_official.photo_path = f"/uploads/{filename}"
        db.commit()
        db.refresh(db_official)
        
    return db_official

@router.put("/{official_id}", response_model=OfficialOut)
async def update_official(
    official_id: int,
    name: Optional[str] = Form(None),
    designation: Optional[str] = Form(None),
    mobile: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    department: Optional[str] = Form(None),
    photo_file: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_official = db.query(Official).filter(Official.id == official_id).first()
    if not db_official:
        raise HTTPException(status_code=404, detail="Official not found")
        
    if name is not None:
        db_official.name = name
    if designation is not None:
        db_official.designation = designation
    if mobile is not None:
        db_official.mobile = mobile
    if email is not None:
        db_official.email = email
    if department is not None:
        db_official.department = department
        
    if photo_file:
        # Delete old photo if it exists
        if db_official.photo_path:
            old_filename = db_official.photo_path.replace("/uploads/", "")
            old_path = os.path.join(settings.UPLOAD_DIR, old_filename)
            if os.path.exists(old_path):
                try:
                    os.remove(old_path)
                except Exception:
                    pass
                    
        # Save new photo
        file_ext = os.path.splitext(photo_file.filename)[1]
        filename = f"official_{db_official.id}_{int(time.time())}{file_ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(photo_file.file, buffer)
            
        db_official.photo_path = f"/uploads/{filename}"
        
    db.commit()
    db.refresh(db_official)
    return db_official

@router.delete("/{official_id}")
def delete_official(
    official_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_official = db.query(Official).filter(Official.id == official_id).first()
    if not db_official:
        raise HTTPException(status_code=404, detail="Official not found")
        
    # Delete photo from disk if exists
    if db_official.photo_path:
        filename = db_official.photo_path.replace("/uploads/", "")
        path = os.path.join(settings.UPLOAD_DIR, filename)
        if os.path.exists(path):
            try:
                os.remove(path)
            except Exception:
                pass
                
    db.delete(db_official)
    db.commit()
    return {"message": "Official deleted successfully"}
