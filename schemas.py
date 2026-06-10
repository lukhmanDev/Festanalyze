from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

# Token schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

# User schemas
class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str
    password: str
    role: Optional[str] = "admin"

class UserOut(BaseModel):
    id: int
    username: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    username: Optional[str] = None
    current_password: Optional[str] = None
    new_password: Optional[str] = None

# Festival Settings schemas
class FestivalSettingsCreate(BaseModel):
    fest_name: str
    fest_date: str

class FestivalSettingsOut(BaseModel):
    id: int
    fest_name: Optional[str] = None
    fest_date: Optional[str] = None
    fest_logo: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Team schemas
class TeamCreate(BaseModel):
    name: str = Field(..., min_length=1)
    code: str = Field(..., min_length=1)
    leader: str = Field(..., min_length=1)
    description: Optional[str] = None

class TeamUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    leader: Optional[str] = None
    description: Optional[str] = None

class TeamOut(BaseModel):
    id: int
    name: str
    code: str
    leader: str
    description: Optional[str] = None
    created_at: datetime
    student_count: Optional[int] = 0

    class Config:
        from_attributes = True

# Official schemas
class OfficialCreate(BaseModel):
    name: str = Field(..., min_length=1)
    designation: str = Field(..., min_length=1)
    mobile: str = Field(..., min_length=5)
    email: EmailStr
    department: str = Field(..., min_length=1)

class OfficialUpdate(BaseModel):
    name: Optional[str] = None
    designation: Optional[str] = None
    mobile: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None

class OfficialOut(BaseModel):
    id: int
    name: str
    designation: str
    mobile: str
    email: str
    department: str
    photo_path: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Student schemas
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1)
    admission_number: str = Field(..., min_length=1)
    team_id: int
    class_name: str = Field(..., min_length=1)
    mobile: str = Field(..., min_length=5)
    email: EmailStr

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    admission_number: Optional[str] = None
    team_id: Optional[int] = None
    class_name: Optional[str] = None
    mobile: Optional[str] = None
    email: Optional[EmailStr] = None

class StudentOut(BaseModel):
    id: int
    name: str
    admission_number: str
    team_id: int
    class_name: str
    mobile: str
    email: str
    created_at: datetime
    team_name: Optional[str] = None  # Helper field for displaying in table

    class Config:
        from_attributes = True

# Overview Dashboard Stats Schema
class StatsOverview(BaseModel):
    total_teams: int
    total_officials: int
    total_students: int
    active_events: int  # Example stats requested
