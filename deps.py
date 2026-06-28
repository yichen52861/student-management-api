from models import engine
from sqlalchemy.orm import Session


def get_session():
    """每次请求提供一个 ORM Session，请求结束自动关闭"""
    session = Session(engine)
    try:
        yield session
    finally:
        session.close()
