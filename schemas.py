from pydantic import BaseModel


class Register(BaseModel):
    email:str
    password:str


class StudentCreate(BaseModel):
    name:str
    age:int
    student_class:str