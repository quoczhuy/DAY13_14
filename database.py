from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base

DATABASE_URL =  "mysql+pymysql://root@localhost:3306/ecommerce_db,"

engine = create_engine(DATABASE_URL)

LocaSession  =  sessionmaker(
    autoflush= False,
    autocommit = False,
    bind= engine
)
Base = declarative_base()
def get_db():
    try:
        db= LocaSession()
        yield
    finally:
        db.close()