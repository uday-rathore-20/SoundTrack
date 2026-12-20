
from sqlalchemy import inspect, text

from backend.database import engine


def migrate_connected_account():
    inspector = inspect(engine)

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("connected_accounts")
    }

    migrations = {
        "token_type": "ALTER TABLE connected_accounts ADD COLUMN token_type VARCHAR(50)",
        "scope": "ALTER TABLE connected_accounts ADD COLUMN scope VARCHAR(1000)"
    }

    with engine.begin() as connection:
        for column_name, sql in migrations.items():
            if column_name not in existing_columns:
                connection.execute(text(sql))
                print(f"Added column: {column_name}")
            else:
                print(f"Column already exists: {column_name}")

    print("\nConnectedAccount migration completed!")


if __name__ == "__main__":
    migrate_connected_account()
