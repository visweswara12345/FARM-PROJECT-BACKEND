from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: str
    status: str
    reassign_reason: Optional[str] = None


    # Relationship
    medicines: List["Medicine"] = Relationship(back_populates="task")


class Medicine(SQLModel, table=True):
    medicine_id: Optional[int] = Field(default=None, primary_key=True)  # renamed primary key
    name: str
    quantity: int
    task_id: int = Field(foreign_key="task.id")  # foreign key to Task

    # Relationship
    task: Optional[Task] = Relationship(back_populates="medicines")


class Login(SQLModel, table=True):
    user_id: Optional[int] = Field(default=None, primary_key=True)
    username: str
    password: str
    role: str  # "assistant", "manager", or "doctor"