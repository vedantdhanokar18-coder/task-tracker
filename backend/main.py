import os
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import Base, engine, get_db
from .models import User, TaskList, Task
from .schemas import Credentials, Token, ListCreate, ListOut, TaskCreate, TaskUpdate, TaskOut
from .auth import hash_password, verify_password, create_token, get_current_user

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Task Tracker API", version="1.0.0")
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root(): return {"message": "Task Tracker API is running", "docs": "/docs"}

@app.post("/auth/signup", response_model=Token, status_code=201)
def signup(data: Credentials, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == data.email.lower())):
        raise HTTPException(409, "An account with this email already exists")
    user = User(email=data.email.lower(), password_hash=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_token(user.id)}

@app.post("/auth/login", response_model=Token)
def login(data: Credentials, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": create_token(user.id)}

@app.get("/lists", response_model=list[ListOut])
def get_lists(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(TaskList).where(TaskList.user_id == user.id).order_by(TaskList.id)).all()

@app.post("/lists", response_model=ListOut, status_code=201)
def create_list(data: ListCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = TaskList(name=data.name.strip(), user_id=user.id)
    db.add(item); db.commit(); db.refresh(item); return item

def owned_list(list_id: int, db: Session, user: User):
    item = db.scalar(select(TaskList).where(TaskList.id == list_id, TaskList.user_id == user.id))
    if not item: raise HTTPException(404, "List not found")
    return item

@app.delete("/lists/{list_id}", status_code=204)
def delete_list(list_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = owned_list(list_id, db, user); db.delete(item); db.commit()

@app.get("/tasks", response_model=list[TaskOut])
def get_tasks(list_id: int | None = None, status: str = Query("All", pattern="^(All|Active|Completed)$"), search: str = "", db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = select(Task).join(TaskList).where(TaskList.user_id == user.id)
    if list_id is not None: query = query.where(Task.list_id == list_id)
    if status == "Active": query = query.where(Task.done.is_(False))
    if status == "Completed": query = query.where(Task.done.is_(True))
    if search.strip(): query = query.where(Task.title.ilike(f"%{search.strip()}%"))
    return db.scalars(query.order_by(Task.id.desc())).all()

@app.post("/lists/{list_id}/tasks", response_model=TaskOut, status_code=201)
def create_task(list_id: int, data: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    owned_list(list_id, db, user)
    item = Task(title=data.title.strip(), priority=data.priority, due_date=data.due_date, list_id=list_id)
    db.add(item); db.commit(); db.refresh(item); return item

def owned_task(task_id: int, db: Session, user: User):
    item = db.scalar(select(Task).join(TaskList).where(Task.id == task_id, TaskList.user_id == user.id))
    if not item: raise HTTPException(404, "Task not found")
    return item

@app.patch("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, data: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = owned_task(task_id, db, user)
    for key, value in data.model_dump(exclude_unset=True).items(): setattr(item, key, value)
    db.commit(); db.refresh(item); return item

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = owned_task(task_id, db, user); db.delete(item); db.commit()
