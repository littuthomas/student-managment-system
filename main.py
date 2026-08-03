from fastapi import FastAPI
from fastapi import Request
from fastapi import Depends
from fastapi import Form
from fastapi.responses import RedirectResponse

from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from sqlalchemy.orm import Session

import models
import auth

from database import (
    engine,
    get_db
)


models.Base.metadata.create_all(
    bind=engine
)

app = FastAPI()


app.mount(
    "/static",
    StaticFiles(
        directory="static"
    ),
    name="static"
)

templates = Jinja2Templates(
    directory="templates"
)


def get_logged_in_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        return None
    try:
        from jose import JWTError, jwt
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
    except JWTError:
        return None
    user = db.query(models.User).filter(models.User.username == username).first()
    return user


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        name="home.html",
        request=request
    )


@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        name="login.html",
        request=request
    )


@app.post("/login")
def login_post(
    request: Request,
    username: str = Form(),
    password: str = Form(),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not auth.verify_password(password, user.password):
        return templates.TemplateResponse(
            name="login.html",
            request=request,
            context={"error": "Invalid username or password"}
        )
    access_token = auth.create_access_token(data={"sub": user.username})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie(key="access_token", value=access_token, httponly=True)
    return response


@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        name="register.html",
        request=request
    )


@app.post("/register")
def register_post(
    request: Request,
    username: str = Form(),
    email: str = Form(),
    password: str = Form(),
    db: Session = Depends(get_db)
):
    existing_user = db.query(models.User).filter(
        (models.User.username == username) | (models.User.email == email)
    ).first()
    if existing_user:
        return templates.TemplateResponse(
            name="register.html",
            request=request,
            context={"error": "Username or email already exists"}
        )
    hashed_password = auth.hash_password(password)
    new_user = models.User(
        username=username,
        email=email,
        password=hashed_password
    )
    db.add(new_user)
    db.commit()
    access_token = auth.create_access_token(data={"sub": new_user.username})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie(key="access_token", value=access_token, httponly=True)
    return response


@app.get("/dashboard")
def dashboard(
    request: Request,
    db: Session = Depends(get_db)
):
    current_user = get_logged_in_user(request, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=302)

    students = db.query(
        models.Student
    ).filter(
        models.Student.user_id == current_user.id
    ).all()

    return templates.TemplateResponse(
        name="dashboard.html",
        request=request,
        context={
            "students": students,
            "username": current_user.username
        }
    )


@app.post("/student/add")
def add_student(
    request: Request,
    name: str = Form(),
    age: int = Form(),
    course: str = Form(),
    student_class: str = Form(),
    db: Session = Depends(get_db)
):
    current_user = get_logged_in_user(request, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=302)

    student = models.Student(
        name=name,
        age=age,
        course=course,
        student_class=student_class,
        user_id=current_user.id
    )

    db.add(student)
    db.commit()

    return RedirectResponse(url="/dashboard", status_code=302)


@app.get("/student/delete/{student_id}")
def delete_student(
    request: Request,
    student_id: int,
    db: Session = Depends(get_db)
):
    current_user = get_logged_in_user(request, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=302)

    student = db.query(models.Student).filter(
        models.Student.id == student_id,
        models.Student.user_id == current_user.id
    ).first()

    if student:
        db.delete(student)
        db.commit()

    return RedirectResponse(url="/dashboard", status_code=302)


@app.get("/student/edit/{student_id}")
def edit_student_page(
    request: Request,
    student_id: int,
    db: Session = Depends(get_db)
):
    current_user = get_logged_in_user(request, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=302)

    student = db.query(models.Student).filter(
        models.Student.id == student_id,
        models.Student.user_id == current_user.id
    ).first()

    if not student:
        return RedirectResponse(url="/dashboard", status_code=302)

    return templates.TemplateResponse(
        name="edit.html",
        request=request,
        context={"student": student}
    )


@app.post("/student/update/{student_id}")
def update_student(
    request: Request,
    student_id: int,
    name: str = Form(),
    age: int = Form(),
    course: str = Form(),
    student_class: str = Form(),
    db: Session = Depends(get_db)
):
    current_user = get_logged_in_user(request, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=302)

    student = db.query(models.Student).filter(
        models.Student.id == student_id,
        models.Student.user_id == current_user.id
    ).first()

    if student:
        student.name = name
        student.age = age
        student.course = course
        student.student_class = student_class
        db.commit()

    return RedirectResponse(url="/dashboard", status_code=302)


@app.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie("access_token")
    return response
