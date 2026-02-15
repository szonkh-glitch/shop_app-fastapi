from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

DB_URl = 'postgresql://postgres:nursultan2201@localhost/FastAPI'
engine = create_engine(DB_URl)
sessional = sessionmaker(bind=engine)
Base = declarative_base()