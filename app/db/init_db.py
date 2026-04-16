# app/db/init_db.py

from db.sessions import engine, Base
Base.metadata.create_all(bind=engine)