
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


class MemberRoleUpdate(BaseModel):
    role: str = Field(
        pattern="^(admin|manager|member)$"
    )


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



# Update organization member role
@router.patch("/{organization_id}/members/{target_user_id}/role")
def update_member_role(
    organization_id: int,
    target_user_id: int,
    data: MemberRoleUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_authenticated_user)
):
    # Get requester's membership
    requester = db.query(Membership).filter(
        Membership.user_id == user.id,
        Membership.organization_id == organization_id
    ).first()

    if not requester:
        raise HTTPException(403, "You are not a member of this organization")

    if requester.role not in ["owner", "admin"]:
        raise HTTPException(403, "Permission denied")

    # Find target member
    target = db.query(Membership).filter(
        Membership.user_id == target_user_id,
        Membership.organization_id == organization_id
    ).first()

    if not target:
        raise HTTPException(404, "Member not found")

    # Protect owner
    if target.role == "owner":
        raise HTTPException(403, "Owner role cannot be changed")

    # Only owner can manage admins
    if target.role == "admin" and requester.role != "owner":
        raise HTTPException(403, "Only owner can modify an admin")

    # Only owner can promote someone to admin
    if data.role == "admin" and requester.role != "owner":
        raise HTTPException(403, "Only owner can assign admin role")

    # Prevent admins from changing their own role
    if target_user_id == user.id:
        raise HTTPException(403, "You cannot change your own role")

    target.role = data.role

    db.commit()
    db.refresh(target)

    return {
        "message": "Member role updated successfully",
        "user_id": target_user_id,
        "new_role": target.role
    }


# Remove organization member
@router.delete("/{organization_id}/members/{target_user_id}")
def remove_member(
    organization_id: int,
    target_user_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_authenticated_user)
):
    # Get requester's membership
    requester = db.query(Membership).filter(
        Membership.user_id == user.id,
        Membership.organization_id == organization_id
    ).first()

    if not requester:
        raise HTTPException(403, "You are not a member of this organization")

    if requester.role not in ["owner", "admin"]:
        raise HTTPException(403, "Permission denied")

    # Find target member
    target = db.query(Membership).filter(
        Membership.user_id == target_user_id,
        Membership.organization_id == organization_id
    ).first()

    if not target:
        raise HTTPException(404, "Member not found")

    # Protect owner
    if target.role == "owner":
        raise HTTPException(403, "Organization owner cannot be removed")

    # Only owner can remove admins
    if target.role == "admin" and requester.role != "owner":
        raise HTTPException(403, "Only owner can remove an admin")

    # Prevent self-removal through this endpoint
    if target_user_id == user.id:
        raise HTTPException(403, "You cannot remove yourself here")

    db.delete(target)
    db.commit()

    return {
        "message": "Member removed successfully",
        "user_id": target_user_id
    }
