from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    username: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    uid: str
    email: EmailStr
    username: str
    token: str
    refreshToken: str

class UserMeOut(BaseModel):
    uid: str
    email: EmailStr
    username: str
