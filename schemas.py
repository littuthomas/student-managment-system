from pydantic import BaseModel
from pydantic import EmailStr


class Register(BaseModel):

    username: str

    email: EmailStr

    password: str


class StudentCreate(BaseModel):

    name: str

    age: int

    course: str

    student_class: str