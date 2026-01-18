from sqlalchemy import Integer, ForeignKey, Table, Column

from ..models import Base

like_table = Table(
    "likes",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("tweet_id", Integer, ForeignKey("tweets.id"), primary_key=True),
)
