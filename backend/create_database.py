"""Create the PostgreSQL database"""
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Read DATABASE_URL from .env
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# Extract connection details
# Format: postgresql://username:password@host:port/database
parts = DATABASE_URL.replace("postgresql://", "").split("@")
user_pass = parts[0].split(":")
host_port_db = parts[1].split("/")
host_port = host_port_db[0].split(":")

username = user_pass[0]
password = user_pass[1]
host = host_port[0]
port = host_port[1]
database = host_port_db[1]

print(f"🔧 Creating database '{database}'...")

# Connect to PostgreSQL server (not to a specific database)
try:
    conn = psycopg2.connect(
        dbname='postgres',  # Connect to default postgres database
        user=username,
        password=password,
        host=host,
        port=port
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (database,))
    exists = cursor.fetchone()
    
    if exists:
        print(f"✅ Database '{database}' already exists!")
    else:
        # Create database
        cursor.execute(sql.SQL("CREATE DATABASE {}").format(
            sql.Identifier(database)
        ))
        print(f"✅ Database '{database}' created successfully!")
    
    cursor.close()
    conn.close()
    
    print(f"\n🎯 Next steps:")
    print(f"   1. Run: python seed_db.py")
    print(f"   2. Run: python -m app.main")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print(f"\n💡 Make sure:")
    print(f"   - PostgreSQL is running")
    print(f"   - Your password in .env is correct")
    print(f"   - PostgreSQL is accepting connections")
