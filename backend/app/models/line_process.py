"""Append-only manually entered line process snapshots."""
from sqlalchemy import Column, DateTime, Float, ForeignKey, Index, Integer, String
from app.database.session import Base


class LineProcessReading(Base):
    __tablename__ = 'line_process_readings'
    __table_args__ = (Index('ix_line_process_latest', 'line_id', 'id'),)
    id = Column(Integer, primary_key=True)
    line_id = Column(Integer, ForeignKey('lines.id'), nullable=False)
    aluminium_grade = Column(String(80))
    uts_mpa = Column(Float)
    emulsion_pct = Column(Float)
    emulsion_temp_c = Column(Float)
    stand_oil_level = Column(String(80))
    stand_oil_grade = Column(String(120))
    recorded_by = Column(String(100), nullable=False)
    recorded_at = Column(DateTime, nullable=False)
