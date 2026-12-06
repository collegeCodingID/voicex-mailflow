
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.routes.auth import get_authenticated_user

router = APIRouter(
    prefix="/api/organizations",
    tags=["Organizations"]
)


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)


# Create organization
@router.post("/", status_code=201)
def create_organization(
    data: OrganizationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_authenticated_user)
):
    organization = Organization(
        name=data.name.strip(),
        created_at=int(
            datetime.now(timezone.utc).timestamp()
        )
    )

    db.add(organization)
    db.flush()

    membership = Membership(
        user_id=user.id,
        organization_id=organization.id,
        role="owner"
    )

    db.add(membership)
    db.commit()
    db.refresh(organization)

    return {
        "message": "Organization created successfully",
        "organization_id": organization.id,
        "name": organization.name,
        "role": "owner"
    }


# List organizations belonging to current user
@router.get("/")
def list_organizations(
    db: Session = Depends(get_db),
    user: User = Depends(get_authenticated_user)
):
    memberships = (
        db.query(Membership, Organization)
        .join(
            Organization,
            Membership.organization_id == Organization.id
        )
        .filter(Membership.user_id == user.id)
        .all()
    )

    return [
        {
            "organization_id": organization.id,
            "name": organization.name,
            "role": membership.role
        }
        for membership, organization in memberships
    ]


# View organization members
@router.get("/{organization_id}/members")
def organization_members(
    organization_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_authenticated_user)
):
    membership = db.query(Membership).filter(
        Membership.user_id == user.id,
        Membership.organization_id == organization_id
    ).first()

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this organization"
        )

    members = (
        db.query(Membership, User)
        .join(User, Membership.user_id == User.id)
        .filter(Membership.organization_id == organization_id)
        .all()
    )

    return [
        {
            "user_id": member.id,
            "name": member.name,
            "email": member.email,
            "role": membership.role
        }
        for membership, member in members
    ]
