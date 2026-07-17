from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.sql import func

from app.database.database import Base


class Dataset(Base):
    """
    Stores metadata for every uploaded dataset.
    """

    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)

    dataset_id = Column(String, unique=True, index=True, nullable=False)

    original_filename = Column(String, nullable=False)

    stored_filename = Column(String, nullable=False)

    file_path = Column(String, nullable=False)

    rows = Column(Integer)

    columns = Column(Integer)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )