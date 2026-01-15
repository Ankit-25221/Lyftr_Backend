from sqlalchemy import create_engine, MetaData, Table, Column, Text
from app.config import settings


engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}
)


metadata = MetaData()


messages = Table(
    "messages",
    metadata,
    Column("message_id", Text, primary_key=True),
    Column("from_msisdn", Text, nullable=False),
    Column("to_msisdn", Text, nullable=False),
    Column("ts", Text, nullable=False),
    Column("text", Text),
    Column("created_at", Text, nullable=False),
)


def init_db():
    metadata.create_all(engine)
