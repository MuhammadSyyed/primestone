from sqlalchemy.orm import Session

from app.models import Notification


def notify(
    db: Session,
    user_id: int,
    *,
    title: str,
    body: str = "",
    type: str = "info",
    link: str | None = None,
) -> Notification:
    n = Notification(
        user_id=user_id,
        title=title,
        body=body,
        type=type,
        link=link,
    )
    db.add(n)
    return n
