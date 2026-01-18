from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..models import Base


class Media(Base):
    __tablename__ = "media"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    tweet_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tweets.id"), nullable=False, index=True
    )
    file_path: Mapped[str] = mapped_column(String(300), nullable=False, index=True)

    tweet: Mapped["Tweet"] = relationship("Tweet", back_populates="attachments")
