from datetime import datetime
from sqlalchemy import String, Text, DateTime, Enum
from sqlalchemy.orm import Mapped, mapped_column

from app import db


class Post(db.Model):
    __tablename__ = 'posts'

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    posted: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )

    category: Mapped[str] = mapped_column(
        Enum('news', 'publication', 'tech', 'other'),
        default='other'
    )
    is_active: Mapped[bool] = mapped_column(
        default=True
    )

    author: Mapped[str] = mapped_column(
        String(20), default='Anonymous'
    )
    def __repr__(self):
        return f'<Post(id={self.id}, title={self.title})>'