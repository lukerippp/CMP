from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime
from backend.db.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(String(36), primary_key=True)
    filename = Column(String(255), nullable=False)
    doc_type = Column(String(64), nullable=False)
    processed_at = Column(DateTime, default=datetime.utcnow)
    card_json = Column(Text, nullable=False)
