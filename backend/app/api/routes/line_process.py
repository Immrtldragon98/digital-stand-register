from datetime import datetime
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator, model_validator
from sqlalchemy.orm import Session
from app.auth.dependencies import require_operator
from app.database.session import get_db
from app.models.activity_log import ActivityLog
from app.models.line import Line
from app.models.line_process import LineProcessReading
from app.models.user import User
from app.services.command_service import run_command

router = APIRouter()
FIELDS = ('aluminium_grade', 'uts_mpa', 'emulsion_pct', 'emulsion_temp_c', 'stand_oil_level', 'stand_oil_grade')


class ReadingInput(BaseModel):
    request_id: UUID
    expected_reading_id: int | None = Field(default=None, ge=1)
    aluminium_grade: str | None = Field(default=None, max_length=80)
    uts_mpa: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    emulsion_pct: float | None = Field(default=None, ge=0, le=100, allow_inf_nan=False)
    emulsion_temp_c: float | None = Field(default=None, ge=-273.15, allow_inf_nan=False)
    stand_oil_level: str | None = Field(default=None, max_length=80)
    stand_oil_grade: str | None = Field(default=None, max_length=120)

    @field_validator('aluminium_grade', 'stand_oil_level', 'stand_oil_grade', mode='before')
    @classmethod
    def trim(cls, value):
        return (value.strip() or None) if isinstance(value, str) else value

    @model_validator(mode='after')
    def not_empty(self):
        if all(getattr(self, name) is None for name in FIELDS):
            raise ValueError('Enter at least one measured or recorded field.')
        return self


def present(row):
    return {**{field: getattr(row, field) for field in FIELDS}, 'id': row.id, 'line_id': row.line_id,
            'recorded_by': row.recorded_by, 'recorded_at': row.recorded_at.isoformat() + 'Z'}


@router.get('/{line_id}/process')
def readings(line_id: int, db: Session = Depends(get_db)):
    if db.get(Line, line_id) is None:
        raise HTTPException(404, 'Line not found.')
    rows = db.query(LineProcessReading).filter_by(line_id=line_id).order_by(LineProcessReading.id.desc()).limit(10).all()
    return {'latest': present(rows[0]) if rows else None, 'history': [present(row) for row in rows],
            'history_limit': 10, 'basis': 'Manual entry; timestamp is when the entry was saved, not a sensor reading.'}


@router.post('/{line_id}/process', status_code=201)
def record(line_id: int, payload: ReadingInput, db: Session = Depends(get_db), user: User = Depends(require_operator)):
    def save():
        line = db.query(Line).filter_by(id=line_id).with_for_update().first()
        if line is None:
            raise HTTPException(404, 'Line not found.')
        latest = db.query(LineProcessReading).filter_by(line_id=line_id).order_by(LineProcessReading.id.desc()).first()
        if (latest.id if latest else None) != payload.expected_reading_id:
            raise HTTPException(409, 'Another process entry was saved for this line. Refresh and review it before saving yours.')
        now = datetime.utcnow()
        row = LineProcessReading(line_id=line_id, recorded_by=user.username, recorded_at=now,
                                 **payload.model_dump(include=set(FIELDS)))
        db.add(row); db.flush()
        db.add(ActivityLog(user_id=user.id, action='RECORD_LINE_PROCESS', details=f'{line.name}: manual process snapshot #{row.id}.', timestamp=now))
        return present(row)
    return run_command(db, user.id, str(payload.request_id), 'LINE_PROCESS_READING',
                       {'line_id': line_id, **payload.model_dump(mode='json')}, save)
