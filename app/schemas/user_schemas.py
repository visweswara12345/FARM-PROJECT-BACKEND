from sqlmodel import SQLModel


# ===============================
# Task creation (Assistant → Manager)
# ===============================
class TaskCreate(SQLModel):
    title: str
    description: str


# ===============================
# Doctor reply (Medicine details)
# ===============================
class MedicineCreate(SQLModel):
    name: str
    quantity: int
    task_id: int


# ===============================
# Login schema
# ===============================
class LoginData(SQLModel):
    username: str
    password: str
    role: str   # assistant / manager / doctor


# ===============================
# Reassign reason (Assistant → Doctor)
# ===============================
class ReassignReason(SQLModel):
    reason: str
