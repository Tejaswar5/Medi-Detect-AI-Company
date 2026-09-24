from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError

from app.services.auth_service import decode_access_token


# ============================================================
# HTTP BEARER SECURITY
# ============================================================

security = HTTPBearer(
    auto_error=False
)


# ============================================================
# CURRENT USER DEPENDENCY
# ============================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        security
    )
):
    # ========================================================
    # 1. CHECK AUTHORIZATION HEADER
    # ========================================================

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    # ========================================================
    # 2. CHECK AUTHENTICATION SCHEME
    # ========================================================

    if credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication scheme.",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    token = credentials.credentials.strip()


    # ========================================================
    # 3. CHECK TOKEN EXISTS
    # ========================================================

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token is missing.",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    # ========================================================
    # 4. DECODE TOKEN
    # ========================================================

    try:

        payload = decode_access_token(
            token
        )


    except JWTError:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=(
                "Invalid or expired authentication token."
            ),
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    except (TypeError, ValueError):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=(
                "Invalid authentication token."
            ),
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    # ========================================================
    # 5. VALIDATE TOKEN PAYLOAD
    # ========================================================

    if not isinstance(
        payload,
        dict
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    user_id = payload.get(
        "sub"
    )

    email = payload.get(
        "email"
    )


    # ========================================================
    # 6. REQUIRED CLAIMS
    # ========================================================

    if not user_id or not email:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=(
                "Authentication token is missing "
                "required information."
            ),
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    # ========================================================
    # 7. VALIDATE USER ID
    # ========================================================

    try:

        user_id = int(
            user_id
        )

    except (
        TypeError,
        ValueError
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user identity in token.",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    if user_id <= 0:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user identity in token.",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    # ========================================================
    # 8. VALIDATE EMAIL
    # ========================================================

    if not isinstance(
        email,
        str
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email in authentication token.",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    email = email.strip().lower()


    if not email:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email in authentication token.",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


    # ========================================================
    # 9. RETURN CURRENT USER
    # ========================================================

    return {
        "id": user_id,
        "email": email,
    }