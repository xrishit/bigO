from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Boolean, ForeignKey
from sqlalchemy.sql import func
from backend.db.database import Base


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(String, primary_key=True, index=True)
    language = Column(String(16), index=True, nullable=False)
    code = Column(Text, nullable=False)
    status = Column(String(32), default="pending")  # pending | analyzing | completed | failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Result(Base):
    __tablename__ = "results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    submission_id = Column(String, ForeignKey("submissions.id"), index=True)

    # Static analysis
    static_time_complexity = Column(String(128))
    static_space_complexity = Column(String(128))
    detected_structures = Column(JSON, default=list)
    loop_details = Column(JSON, default=list)
    has_recursion = Column(Boolean, default=False)
    optimization_suggestions = Column(JSON, default=list)

    # Dynamic analysis
    dynamic_time_points = Column(JSON, default=list)  # [{input_size, time_ms, mem_mb}]

    error_message = Column(Text, nullable=True)
