from pydantic import BaseModel, ConfigDict, EmailStr


class CreateUser(BaseModel):
    model_config = ConfigDict(strict=True)

    username: str
    email: EmailStr 
    password: str 
    is_active: bool = True
    

class ReadUser(BaseModel):
    id: int
    username: str
    email: EmailStr 
    is_active: bool = True