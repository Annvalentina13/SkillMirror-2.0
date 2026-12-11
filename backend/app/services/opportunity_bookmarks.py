from uuid import UUID

from sqlalchemy import select, delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.db.opportunity_bookmark import OpportunityBookmark
from app.schemas.opportunity import Opportunity


def serialize_bookmark(bookmark):

    return {
        "id": str(bookmark.id),
        "opportunity_id": bookmark.opportunity_id,
        "provider": bookmark.provider,
        "opportunity": bookmark.opportunity_snapshot,
        "created_at": bookmark.created_at.isoformat(),
    }


def add_bookmark(
    db: Session,
    user_id: UUID,
    opportunity: Opportunity,
):

    snapshot = opportunity.model_dump(mode="json")

    statement = insert(OpportunityBookmark).values(
        user_id=user_id,
        opportunity_id=opportunity.id,
        provider=opportunity.provider,
        opportunity_snapshot=snapshot,
    )

    statement = statement.on_conflict_do_nothing(
        constraint="uq_opportunity_bookmarks_user_job"
    )

    db.execute(statement)
    db.commit()

    bookmark = db.scalar(
        select(OpportunityBookmark).where(
            OpportunityBookmark.user_id == user_id,
            OpportunityBookmark.opportunity_id == opportunity.id,
        )
    )

    return serialize_bookmark(bookmark)


def list_bookmarks(
    db: Session,
    user_id: UUID,
):

    statement = (
        select(OpportunityBookmark)
        .where(
            OpportunityBookmark.user_id == user_id
        )
        .order_by(
            OpportunityBookmark.created_at.desc()
        )
    )

    bookmarks = db.scalars(statement).all()

    return [
        serialize_bookmark(bookmark)
        for bookmark in bookmarks
    ]


def remove_bookmark(
    db: Session,
    user_id: UUID,
    bookmark_id: UUID,
):

    statement = delete(OpportunityBookmark).where(
        OpportunityBookmark.id == bookmark_id,
        OpportunityBookmark.user_id == user_id,
    )

    result = db.execute(statement)
    db.commit()

    return {
        "deleted": result.rowcount > 0
    }