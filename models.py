from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String

from database import Base


class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True
    )

    email = Column(
        String
    )

    password = Column(
        String
    )


class Student(Base):

    __tablename__ = "students"

    id = Column(
        Integer,
        primary_key=True
    )

    name = Column(
        String
    )

    age = Column(
        Integer
    )

    student_class = Column(
        String
    )