from pydantic import BaseModel, EmailStr, Field
from typing import Literal, Optional
class Register(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
class Login(BaseModel):
    email: EmailStr
    password: str
class ResearchRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=250)
    research_type: Literal["General Overview","Technical Research","Academic Research","Beginner-Friendly Explanation"]
class SummaryRequest(BaseModel):
    text: str = Field(min_length=30, max_length=20000)
    summary_type: Literal["Short summary","Detailed summary","Bullet-point summary"]
class NoteRequest(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    content: str = Field(min_length=1, max_length=12000)
class NoteEdit(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
