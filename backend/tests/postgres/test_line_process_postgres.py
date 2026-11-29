from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.line import Line
from app.models.user import User
from app.models.line_process import LineProcessReading
from app.api.routes.line_process import ReadingInput, record


def test_migration_and_concurrent_entries_never_lose_an_update(pg_engine):
    with Session(pg_engine) as db:
        line=Line(name='Process test');user=User(username='process-test',role_id=1,hashed_password='test')
        db.add_all([line,user]);db.commit();line_id,user_id=line.id,user.id
    def save(_):
        with Session(pg_engine) as db:
            try:return record(line_id,ReadingInput(request_id=uuid4(),aluminium_grade='EC'),db,db.get(User,user_id))
            except HTTPException as error:return error.status_code
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(save,range(2)))
    assert sum(isinstance(r,dict) for r in results)==1 and results.count(409)==1
    with Session(pg_engine) as db:assert db.query(LineProcessReading).count()==1
