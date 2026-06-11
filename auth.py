from passlib.context import CryptContext
from jose import jwt
import datetime


pwd=CryptContext(
schemes=["bcrypt"]
)

SECRET="student123"


def hash_password(password):

    return pwd.hash(password)


def verify(password,hashed):

    return pwd.verify(
        password,
        hashed
    )


def create_token(data):

    payload=data.copy()

    payload["exp"]=(
        datetime.datetime.utcnow()
        +
        datetime.timedelta(hours=24)
    )

    return jwt.encode(
        payload,
        SECRET,
        algorithm="HS256"
    )