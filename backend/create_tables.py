from app.database.connection import Base, engine

# Import models so SQLAlchemy knows about all tables.
from app.database.models import (
    Patient,
    SymptomScreening,
    XRayScreening,
)


print("=" * 60)
print("MediDetect AI - Creating TiDB Tables")
print("=" * 60)

try:
    Base.metadata.create_all(bind=engine)

    print("\nTables created successfully!")

    print("\nCreated tables:")
    print("- patients")
    print("- symptom_screenings")
    print("- xray_screenings")

    print("\nDatabase setup completed.")

except Exception as error:
    print("\nFailed to create tables.")
    print("Error:", error)