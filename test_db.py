# test_db.py
import psycopg2

print("Testing connection forcing IPv4 (127.0.0.1)...")
try:
    conn = psycopg2.connect(
        host="localhost",      # <--- FORCED IPv4 HERE
        port="5432",
        dbname="postgres",
        user="postgres",
        password="Avantika@2002"
    )
    print("✅ SUCCESS! Connected to 'postgres' database via IPv4.")
    conn.close()
except Exception as e:
    print("❌ FAILED:", e)