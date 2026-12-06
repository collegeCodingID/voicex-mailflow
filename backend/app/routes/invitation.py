
import hashlib
import secrets
import time

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.invitation import Invitation
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.user import User
from app.routes.auth import get_authenticated_user


router = APIRouter(prefix="/api", tags=["Invitations"])

INVITATION_EXPIRE_SECONDS = 7 * 24 * 60 * 60


class InvitationCreate(BaseModel):
    email: EmailStr
    role: str


class InvitationAccept(BaseModel):
    token: str


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def get_org_membership(db: Session, user_id: int, organization_id: int):
    return db.query(Membership).filter(
        Membership.user_id == user_id,
        Membership.organization_id == organization_id
    ).first()


@router.post("/organizations/{organization_id}/invite")
def invite_member(
    organization_id: int,
    data: InvitationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_authenticated_user)
):
    # Check the requester's organization membership
    requester_membership = get_org_membership(
        db, current_user.id, organization_id
    )

    if not requester_membership:
        raise HTTPException(403, "You are not a member of this organization")

    # Only owner and admin can invite
    if requester_membership.role not in ["owner", "admin"]:
        raise HTTPException(403, "You cannot invite members")

    allowed_roles = ["admin", "manager", "member"]

    if data.role not in allowed_roles:
        raise HTTPException(400, "Invalid invitation role")

    # Only the owner can invite another admin
    if data.role == "admin" and requester_membership.role != "owner":
        raise HTTPException(403, "Only the owner can invite an admin")

    email = str(data.email).strip().lower()

    organization = db.query(Organization).filter(
        Organization.id == organization_id
    ).first()

    if not organization:
        raise HTTPException(404, "Organization not found")

    # Check whether the invited user is already a member
    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        existing_membership = get_org_membership(
            db, existing_user.id, organization_id
        )

        if existing_membership:
            raise HTTPException(409, "User is already a member")

    # Prevent multiple active invitations for the same email
    now = int(time.time())

    existing_invitation = db.query(Invitation).filter(
        Invitation.organization_id == organization_id,
        Invitation.email == email,
        Invitation.accepted_at.is_(None),
        Invitation.expires_at > now
    ).first()

    if existing_invitation:
        raise HTTPException(409, "An active invitation already exists")

    # Generate a secure token; store only its hash
    token = secrets.token_urlsafe(32)

    invitation = Invitation(
        organization_id=organization_id,
        invited_by=current_user.id,
        email=email,
        role=data.role,
        token_hash=hash_token(token),
        expires_at=now + INVITATION_EXPIRE_SECONDS
    )

    db.add(invitation)
    db.commit()
    db.refresh(invitation)

    # Development only: return the token for manual testing.
    # Later, send it through the email provider instead.
    return {
        "message": "Invitation created successfully",
        "invitation_id": invitation.id,
        "email": invitation.email,
        "role": invitation.role,
        "expires_at": invitation.expires_at,
        "development_token": token
    }


@router.get("/organizations/{organization_id}/invitations")
def list_invitations(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_authenticated_user)
):
    requester_membership = get_org_membership(
        db, current_user.id, organization_id
    )

    if not requester_membership:
        raise HTTPException(403, "You are not a member of this organization")

    if requester_membership.role not in ["owner", "admin"]:
        raise HTTPException(403, "You cannot view invitations")

    now = int(time.time())

    invitations = db.query(Invitation).filter(
        Invitation.organization_id == organization_id,
        Invitation.accepted_at.is_(None),
        Invitation.expires_at > now
    ).all()

    return [
        {
            "id": invitation.id,
            "email": invitation.email,
            "role": invitation.role,
            "expires_at": invitation.expires_at
        }
        for invitation in invitations
    ]


@router.post("/invitations/accept")
def accept_invitation(
    data: InvitationAccept,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_authenticated_user)
):
    token_hash = hash_token(data.token)

    invitation = db.query(Invitation).filter(
        Invitation.token_hash == token_hash
    ).first()

    if not invitation:
        raise HTTPException(404, "Invalid invitation token")

    if invitation.accepted_at is not None:
        raise HTTPException(409, "Invitation has already been accepted")

    now = int(time.time())

    if invitation.expires_at <= now:
        raise HTTPException(400, "Invitation has expired")

    if current_user.email.strip().lower() != invitation.email.lower():
        raise HTTPException(
            403,
            "This invitation belongs to a different email address"
        )

    existing_membership = get_org_membership(
        db, current_user.id, invitation.organization_id
    )

    if existing_membership:
        raise HTTPException(409, "You are already a member")

    membership = Membership(
        user_id=current_user.id,
        organization_id=invitation.organization_id,
        role=invitation.role
    )

    invitation.accepted_at = now

    db.add(membership)
    db.commit()

    return {
        "message": "Invitation accepted successfully",
        "organization_id": invitation.organization_id,
        "role": invitation.role
    }



@router.post("/organizations/{organization_id}/invitations/{invitation_id}/resend")
def resend_invitation(
    organization_id: int,
    invitation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_authenticated_user)
):
    # Verify organization membership
    requester_membership = get_org_membership(
        db, current_user.id, organization_id
    )

    if not requester_membership:
        raise HTTPException(403, "You are not a member of this organization")

    if requester_membership.role not in ["owner", "admin"]:
        raise HTTPException(403, "You cannot resend invitations")

    # Find the existing invitation
    invitation = db.query(Invitation).filter(
        Invitation.id == invitation_id,
        Invitation.organization_id == organization_id
    ).first()

    if not invitation:
        raise HTTPException(404, "Invitation not found")

    if invitation.accepted_at is not None:
        raise HTTPException(400, "Invitation already accepted")

    # Generate a fresh token
    token = secrets.token_urlsafe(32)
    now = int(time.time())

    invitation.token_hash = hash_token(token)
    invitation.expires_at = now + INVITATION_EXPIRE_SECONDS

    db.commit()
    db.refresh(invitation)

    return {
        "message": "Invitation resent successfully",
        "invitation_id": invitation.id,
        "email": invitation.email,
        "role": invitation.role,
        "expires_at": invitation.expires_at,
        "development_token": token
    }
