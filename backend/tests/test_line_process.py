from uuid import uuid4
import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
import app.models
from app.database.session import Base, get_db
from app.models.line import Line
from app.models.user import User
from app.models.line_process import LineProcessReading
from app.models.activity_log import ActivityLog
from app.api.routes.line_process import ReadingInput, readings, record
from app.main import app
from app.auth.jwt import create_access_token
from test_feedback import asgi


@pytest.fixture
def db():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([Line(name='W1'), Line(name='W2'), User(username='process-admin',role_id=1,hashed_password='test'),User(username='process-viewer',role_id=3,hashed_password='test')]);session.commit();yield session
    engine.dispose()


def data(**changes):
    return ReadingInput(**{'request_id':uuid4(),'aluminium_grade':'EC','uts_mpa':110,'emulsion_pct':0,'emulsion_temp_c':0,'stand_oil_level':'Normal','stand_oil_grade':'ISO VG 220',**changes})


@pytest.mark.parametrize('changes',[{'uts_mpa':0},{'uts_mpa':float('inf')},{'emulsion_pct':-1},{'emulsion_pct':101},{'emulsion_temp_c':float('nan')},{'stand_oil_grade':'x'*121}])
def test_validation(changes):
    with pytest.raises(ValidationError):data(**changes)


def test_empty_reading_is_not_a_fake_zero():
    with pytest.raises(ValidationError):ReadingInput(request_id=uuid4(),aluminium_grade='   ')


def test_line_isolation_history_receipt_and_stale_form(db):
    user=db.query(User).filter_by(username='process-admin').one()
    payload=data();first=record(1,payload,db,user)
    assert record(1,payload,db,user)==first
    assert first['emulsion_pct']==0 and first['emulsion_temp_c']==0 and first['recorded_by']=='process-admin'
    assert readings(2,db)['latest'] is None
    second=record(1,data(expected_reading_id=first['id'],emulsion_pct=4.5,stand_oil_level='50%'),db,user)
    assert [r['id'] for r in readings(1,db)['history']]==[second['id'],first['id']]
    with pytest.raises(HTTPException) as error:record(1,data(expected_reading_id=first['id']),db,user)
    assert error.value.status_code==409
    assert db.query(LineProcessReading).count()==2 and db.query(ActivityLog).count()==2
    with pytest.raises(HTTPException):record(1,data(request_id=payload.request_id,uts_mpa=150),db,user)
    with pytest.raises(HTTPException) as error:record(999,data(),db,user)
    assert error.value.status_code==404


def test_public_reads_operator_writes_and_staging_blocks_writes(db,monkeypatch):
    app.dependency_overrides[get_db]=lambda:db
    admin=create_access_token({'sub':'process-admin'});viewer=create_access_token({'sub':'process-viewer'})
    try:
        assert asgi('GET','/api/v1/plant/lines/1/process')==200
        payload=data().model_dump(mode='json')
        assert asgi('POST','/api/v1/plant/lines/1/process',payload)==401
        assert asgi('POST','/api/v1/plant/lines/1/process',payload,viewer)==403
        assert asgi('POST','/api/v1/plant/lines/1/process',payload,admin)==201
        monkeypatch.setenv('DSR_ENVIRONMENT','staging')
        assert asgi('POST','/api/v1/plant/lines/1/process',data().model_dump(mode='json'),admin)==403
        assert db.query(LineProcessReading).count()==1
    finally:app.dependency_overrides.pop(get_db,None)
