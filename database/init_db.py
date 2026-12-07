from database.database import Base, engine
from models.sessions import Sessions
from models.users import Users


def init_db():
    Base.metadata.create_all(bind=engine, tables=[Users.__table__, Sessions.__table__])
