"""
Script to recreate missing database tables without losing existing data.
Run this if you accidentally drop a table.
"""

from app.core.database import init_db

if __name__ == "__main__":
    print("Recreating database tables...")
    init_db()
    print("✓ Tables recreated successfully!")
    print("Your existing thoughts are preserved.")
