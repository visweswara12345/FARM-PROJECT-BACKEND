from fastapi import Depends,APIRouter,HTTPException
from sqlmodel import select,Session
from app.database import get_session
from app.schemas.user_schemas import TaskCreate,MedicineCreate,LoginData,ReassignReason
from app.models.user_model import Task,Medicine,Login
from typing import List

router=APIRouter()
# Assistant sends data
# This is a decorator.

# It tells FastAPI:
# 👉 “When a POST request comes to /assistant/task, run the function below.”

# router means this endpoint belongs to an APIRouter, not the main app
@router.post("/assistant/task")
# data is the request body sent by the client (JSON).

# TaskCreate is a Pydantic schema.

# FastAPI:

# Reads JSON from request body

# Validates it

# Converts it into a Python object (data)
# forsession
# This is dependency injection.

# get_session provides a database session.

# FastAPI automatically:

# Calls get_session()

# Passes the returned DB session into session

# Session is from SQLAlchemy / SQLModel
# Creates a new Task object (database model).

# This does not save it to the database yet.

# Task is your DB model / table
def assistant_create_task(
    data: TaskCreate,
    session: Session = Depends(get_session)
):
    task = Task(
        title=data.title,
        description=data.description,
        status="manager"
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task

@router.get("/manager/tasks")
def manager_tasks(session: Session = Depends(get_session)):
    return session.exec(
        select(Task).where(Task.status == "manager")
    ).all()

@router.put("/manager/send/{task_id}")
def send_to_doctor(task_id: int, session: Session = Depends(get_session)):
    task = session.get(Task, task_id)
    task.status = "doctor"
    session.add(task)
    session.commit()
    return task

@router.get("/doctor/tasks-with-medicine")
def doctor_tasks_with_medicine(session: Session = Depends(get_session)):
    tasks = session.exec(
        select(Task).where(Task.status.in_(["doctor", "reassigned"]))
    ).all()

    result = []
    for task in tasks:
        result.append({
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "reassign_reason": task.reassign_reason,  
            "medicines": [
                {"name": m.name, "quantity": m.quantity}
                for m in task.medicines
            ]
        })

    return result



@router.post("/doctor/reply")
def doctor_description(
    data: MedicineCreate,
    session: Session = Depends(get_session)
):
    medicine = Medicine(
        name=data.name,
        quantity=data.quantity,
        task_id=data.task_id
    )
    session.add(medicine)

    task = session.get(Task, data.task_id)
    if task:
        task.status = "in_process"
        session.add(task)

    session.commit()
    session.refresh(medicine)
    return medicine



@router.get("/assistant/in-process")
def assistant_in_process(session: Session = Depends(get_session)):
    tasks = session.exec(
        select(Task).where(Task.status == "in_process")
    ).all()

    return [
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "medicines": [
                {"name": m.name, "quantity": m.quantity}
                for m in task.medicines
            ]
        }
        for task in tasks
    ]



@router.post("/login")
def login(data: LoginData, session: Session = Depends(get_session)):
    login = session.exec(
        select(Login).where(
            (Login.username == data.username) &
            (Login.password == data.password) &
            (Login.role == data.role)
        )
    ).first()

    if not login:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {"message": "Login successful", "role": login.role, "username": login.username}


@router.put("/assistant/reassign/{task_id}")
def reassign_to_doctor(
    task_id: int,
    data: ReassignReason,   
    session: Session = Depends(get_session)
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = "reassigned"
    task.reassign_reason = data.reason

    session.add(task)
    session.commit()
    session.refresh(task)

    return {"message": "Task reassigned"}






@router.put("/assistant/complete/{task_id}")
def complete_task(task_id: int, session: Session = Depends(get_session)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = "completed"
    session.commit()
    return {"message": "Task completed"}


@router.get("/doctor/new-tasks")
def doctor_new_tasks(session: Session = Depends(get_session)):
    return session.exec(
        select(Task).where(Task.status == "doctor")
    ).all()


@router.get("/doctor/reassigned-tasks")
def doctor_reassigned_tasks(session: Session = Depends(get_session)):
    tasks = session.exec(
        select(Task).where(Task.status == "reassigned")
    ).all()

    return [
        {
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "reassign_reason": t.reassign_reason,
            "medicines": [
                {"name": m.name, "quantity": m.quantity}
                for m in t.medicines
            ]
        }
        for t in tasks
    ]







