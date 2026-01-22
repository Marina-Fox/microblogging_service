from typing import Any, Dict

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .like import like_table


class Tweet(Base):
    __tablename__ = "tweets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    content: Mapped[str] = mapped_column(String(300), nullable=False)
    author_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )

    attachments = relationship(
        "Media", back_populates="tweet", cascade="all, delete-orphan"
    )

    author = relationship("User", back_populates="tweets")

    liking_users = relationship("User", secondary=like_table, back_populates="likes")

    def model_dump(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "content": self.content,
            "attachments": [m.file_path for m in self.attachments],
            "author": {"id": self.author.id, "name": self.author.name},
            "likes": [{"id": u.id, "name": u.name} for u in self.liking_users],
        }
