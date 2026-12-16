from sqlalchemy import text

from app.database.connection import engine


print("=" * 60)
print("MediDetect AI - TiDB Connection Test")
print("=" * 60)

try:
    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT 1")
        )

        print("\nConnection successful!")

        print(
            "Database test result:",
            result.scalar()
        )

        result = connection.execute(
            text("SELECT DATABASE()")
        )

        print(
            "Current database:",
            result.scalar()
        )

        result = connection.execute(
            text("SELECT VERSION()")
        )

        print(
            "TiDB/MySQL version:",
            result.scalar()
        )

        print("\nTiDB Cloud connection is working.")

except Exception as error:

    print("\nTiDB connection failed.")
    print("Error type:", type(error).__name__)