from typing import Optional

from sqlalchemy import insert, select, func, text
from sqlalchemy.exc import IntegrityError

from app.models import messages, engine


def insert_message(data: dict) -> bool:
    """
    Insert message into database.
    Returns True if a new row was created,
    Returns False if message_id already exists (idempotency).
    """
    try:
        with engine.begin() as conn:
            conn.execute(
                insert(messages).values(**data)
            )
        return True
    except IntegrityError:
        
        return False


def list_messages(
    limit: int,
    offset: int,
    from_: Optional[str],
    since: Optional[str],
    q: Optional[str],
):
    """
    Fetch messages with pagination and filters.
    """
    with engine.connect() as conn:
        stmt = select(messages)

        if from_:
            stmt = stmt.where(messages.c.from_msisdn == from_)

        if since:
            stmt = stmt.where(messages.c.ts >= since)

        if q:
            stmt = stmt.where(messages.c.text.ilike(f"%{q}%"))

        stmt = stmt.order_by(messages.c.ts, messages.c.message_id)

        total = conn.execute(
            select(func.count()).select_from(stmt.subquery())
        ).scalar()

        rows = conn.execute(
            stmt.limit(limit).offset(offset)
        ).fetchall()

    return {
        "data": [dict(row) for row in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


def stats():
    """
    Aggregate message statistics.
    """
    with engine.connect() as conn:
        total_messages = conn.execute(
            select(func.count()).select_from(messages)
        ).scalar()

        senders_count = conn.execute(
            select(func.count(func.distinct(messages.c.from_msisdn)))
        ).scalar()

        top_senders = conn.execute(
            text("""
                SELECT from_msisdn, COUNT(*) as count
                FROM messages
                GROUP BY from_msisdn
                ORDER BY count DESC
                LIMIT 10
            """)
        ).fetchall()

        first_ts = conn.execute(
            select(func.min(messages.c.ts))
        ).scalar()

        last_ts = conn.execute(
            select(func.max(messages.c.ts))
        ).scalar()

    return {
        "total_messages": total_messages or 0,
        "senders_count": senders_count or 0,
        "messages_per_sender": [
            {"from": row[0], "count": row[1]} for row in top_senders
        ],
        "first_message_ts": first_ts,
        "last_message_ts": last_ts,
    }
