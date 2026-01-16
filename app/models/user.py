from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Any, Dict, List

from models import Base, Tweet, like_table, follow_table


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, index=True, unique=True)

    tweets: Mapped[List["Tweet"]] = relationship(
        "Tweet",
        back_populates="author",
        cascade="all, delete-orphan",
        lazy='selectin'
    )
    likes: Mapped[List["Tweet"]] = relationship(
        "Tweet",
        secondary=like_table,
        back_populates="liking_users"
    )
    followers: Mapped[List["User"]] = relationship(  # кто на меня подписан
        "User",
        secondary=follow_table,
        primaryjoin=(follow_table.c.followee_id==id),
        secondaryjoin=(follow_table.c.follower_id==id),
        back_populates="following"
    )
    following: Mapped[List["User"]] = relationship(  # на кого я подписан
        "User",
        secondary=follow_table,
        primaryjoin=(follow_table.c.follower_id==id),
        secondaryjoin=(follow_table.c.followee_id==id),
        back_populates="followers"
    )

    def model_dump(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "followers": [
                {"id": u.id,
                "name": u.name}
                for u in self.followers
            ],
            "following": [
                {"id": u.id,
                "name": u.name}
                for u in self.following
            ]
        }
