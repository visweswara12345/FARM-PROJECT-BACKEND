from sqlmodel import SQLModel, create_engine, Session

DATABASE_URL = "postgresql://postgres:sunil123@localhost:5432/fastapi_login"

engine = create_engine(DATABASE_URL, echo=True)

def create_tables_database():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session