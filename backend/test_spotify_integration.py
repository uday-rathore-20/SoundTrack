
from datetime import datetime, timezone, timedelta
from uuid import uuid4

import backend.models

from sqlalchemy import select

from backend.database import SessionLocal
from backend.models.user import User
from backend.models.connected_account import ConnectedAccount


def test_spotify_integration():

    test_id = uuid4().hex[:12]

    username = f"spotify_test_{test_id}"
    email = f"spotify_test_{test_id}@example.com"
    spotify_id = f"spotify_{test_id}"

    try:
        # 1. Create a test user and Spotify account
        with SessionLocal() as db:

            user = User(
                username=username,
                email=email,
                password_hash="DUMMY_TEST_HASH_NOT_A_REAL_PASSWORD",
                full_name="Spotify Integration Test"
            )

            db.add(user)
            db.flush()

            account = ConnectedAccount(
                user_id=user.id,
                platform="spotify",
                platform_user_id=spotify_id,
                access_token="dummy_access_token",
                refresh_token="dummy_refresh_token",
                token_type="Bearer",
                scope="user-read-private user-read-email",
                token_expiry=datetime.now(timezone.utc)
                + timedelta(hours=1)
            )

            db.add(account)
            db.commit()

            user_id = user.id
            account_id = account.id

        print("Test user and Spotify account created.")

        # 2. Retrieve data using a fresh session
        with SessionLocal() as db:

            account = db.scalar(
                select(ConnectedAccount).where(
                    ConnectedAccount.id == account_id
                )
            )

            assert account is not None
            assert account.platform == "spotify"
            assert account.platform_user_id == spotify_id
            assert account.token_type == "Bearer"
            assert account.scope is not None
            assert account.access_token == "dummy_access_token"
            assert account.refresh_token == "dummy_refresh_token"
            assert account.token_expiry is not None
            assert account.connected_at is not None

            print("Spotify account retrieval: PASSED")
            print("OAuth fields verification: PASSED")

            # 3. Update token information
            account.access_token = "updated_dummy_access_token"
            account.refresh_token = "updated_dummy_refresh_token"

            db.commit()

        # 4. Verify updated values
        with SessionLocal() as db:

            account = db.get(ConnectedAccount, account_id)

            assert account.access_token == "updated_dummy_access_token"
            assert account.refresh_token == "updated_dummy_refresh_token"

            print("Token update verification: PASSED")

        print("\nSPOTIFY DATABASE INTEGRATION TEST PASSED!")

    finally:
        # 5. Remove only the test records
        with SessionLocal() as db:

            account = db.scalar(
                select(ConnectedAccount).where(
                    ConnectedAccount.platform_user_id == spotify_id
                )
            )

            if account is not None:
                db.delete(account)

            user = db.scalar(
                select(User).where(User.username == username)
            )

            if user is not None:
                db.delete(user)

            db.commit()

        print("Temporary test records cleaned up.")


if __name__ == "__main__":
    test_spotify_integration()
