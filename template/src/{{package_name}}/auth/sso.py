"""Sign-in with the customer's identity provider, over OpenID Connect.

Works with Entra ID, Okta, Google and others. While it is on, password sign-in is off, so that
people who leave the company lose access here too.
"""

import secrets
from typing import Annotated, Any

import structlog
from authlib.integrations.starlette_client import OAuth, OAuthError
from fastapi import APIRouter, FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, StringConstraints, ValidationError
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.sessions import SessionMiddleware

from ..db import SessionDep
from ..keys.models import ApiKey
from ..settings import Settings
from .dependencies import SettingsDep, start_browser_session
from .models import User
from .service import password_hash

log = structlog.get_logger(__name__)
router = APIRouter(prefix="/auth/sso", tags=["auth"], include_in_schema=False)


class Identity(BaseModel):
    """What we need from the identity provider."""

    iss: str
    sub: str
    email: Annotated[str, StringConstraints(max_length=254, to_lower=True, pattern=r"^\S+@\S+$")]
    email_verified: bool = False


def install_sso(app: FastAPI, settings: Settings) -> None:
    if not (settings.oidc_issuer and settings.oidc_client_id and settings.oidc_client_secret):
        return
    oauth = OAuth()
    oauth.register(
        "sso",
        client_id=settings.oidc_client_id,
        client_secret=settings.oidc_client_secret.get_secret_value(),
        server_metadata_url=f"{settings.oidc_issuer.rstrip('/')}/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile", "code_challenge_method": "S256"},
    )
    app.state.oauth = oauth
    # Remembers which browser started a sign-in, until it comes back. Not the user's session.
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key.get_secret_value(),
        session_cookie="sso_state",
        path="/api/auth/sso",
        max_age=600,
        https_only=settings.environment != "local",
    )
    app.include_router(router, prefix="/api")


@router.get("/login")
async def login(request: Request, settings: SettingsDep) -> Any:
    callback = f"{settings.public_url.rstrip('/')}/api/auth/sso/callback"
    return await request.app.state.oauth.sso.authorize_redirect(request, callback)


@router.get("/callback")
async def callback(
    request: Request, session: SessionDep, settings: SettingsDep
) -> RedirectResponse:
    try:
        # Checks the state, the nonce, and the signature, issuer, audience and age of the token.
        token = await request.app.state.oauth.sso.authorize_access_token(request)
        identity = Identity.model_validate(token["userinfo"])
    except (OAuthError, ValidationError, KeyError) as error:
        log.warning("sso_failed", reason=type(error).__name__)
        raise HTTPException(401, "Sign-in failed. Go back and try again.") from error
    user = await find_or_create_user(session, identity)
    response = RedirectResponse("/", 303)
    start_browser_session(response, user, settings)
    return response


async def find_or_create_user(session: AsyncSession, identity: Identity) -> User:
    # Emails can change hands. The issuer and subject together always mean the same person.
    subject = f"{identity.iss}|{identity.sub}"
    user = await session.scalar(select(User).where(User.sso_subject == subject))
    if user:
        return user
    user = await session.scalar(select(User).where(User.email == identity.email))
    if user is None:
        # Nobody knows this password, so it cannot be used if password sign-in is turned on again.
        user = User(email=identity.email, password_hash=password_hash.hash(secrets.token_hex()))
        session.add(user)
    elif user.sso_subject or not identity.email_verified:
        # Otherwise anyone who can set their own email at the provider could take over an account.
        raise HTTPException(409, "Another account uses this email. Ask your administrator.")
    else:
        # Whoever made this account may not own the email, so their access ends here.
        user.password_hash = password_hash.hash(secrets.token_hex())
        await session.execute(delete(ApiKey).where(ApiKey.owner_id == user.id))
    user.sso_subject = subject
    await session.commit()
    return user
