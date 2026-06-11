# setup_all.py
import psycopg2
import random

DB_PASSWORD = "Avantika@2002"

print("1. Connecting to default 'postgres' database on 127.0.0.1...")
conn = psycopg2.connect(
    host="127.0.0.1", port="5432", dbname="postgres",
    user="postgres", password=DB_PASSWORD
)
conn.autocommit = True
cur = conn.cursor()

print("2. Checking if 'kyc_db' exists...")
cur.execute("SELECT 1 FROM pg_database WHERE datname = 'kyc_db';")
if not cur.fetchone():
    print("   -> 'kyc_db' not found. Creating it now...")
    cur.execute("CREATE DATABASE kyc_db;")
    print("   -> ✅ Database 'kyc_db' created!")
else:
    print("   -> ✅ Database 'kyc_db' already exists.")

cur.close()
conn.close()

print("\n3. Connecting to 'kyc_db' to create tables...")
conn2 = psycopg2.connect(
    host="127.0.0.1", port="5432", dbname="kyc_db",
    user="postgres", password=DB_PASSWORD
)
cur2 = conn2.cursor()

# Create tables
print("   -> Creating tables...")
cur2.execute("""
CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY, full_name VARCHAR(100), pan_number VARCHAR(10) UNIQUE,
    dob DATE, city VARCHAR(50), customer_since DATE DEFAULT NOW(), account_type VARCHAR(20)
);
CREATE TABLE IF NOT EXISTS kyc_verifications (
    id SERIAL PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
    verified_at TIMESTAMP DEFAULT NOW(), status VARCHAR(20), risk_score INTEGER,
    risk_band VARCHAR(10), rejection_reason VARCHAR(200), verified_by VARCHAR(50)
);
CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
    txn_date TIMESTAMP DEFAULT NOW(), amount NUMERIC(12,2), txn_type VARCHAR(30),
    channel VARCHAR(20), is_suspicious BOOLEAN DEFAULT FALSE, flag_reason VARCHAR(100)
);
CREATE TABLE IF NOT EXISTS aml_alerts (
    id SERIAL PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
    alert_date TIMESTAMP DEFAULT NOW(), alert_type VARCHAR(50),
    severity VARCHAR(10), resolved BOOLEAN DEFAULT FALSE
);
""")
conn2.commit()
print("   -> ✅ Tables created!")

# Seed data
print("\n4. Seeding data into 'kyc_db'...")
names = ["Priya Sharma","Rahul Mehta","Anita Desai","Suresh Kumar","Kavita Patel",
         "Arjun Singh","Deepika Nair","Vikram Bose","Sunita Rao","Manoj Gupta"]

# Clear old data to avoid duplicates
cur2.execute("TRUNCATE aml_alerts, kyc_verifications, transactions, customers RESTART IDENTITY CASCADE;")

for i, name in enumerate(names):
    cur2.execute("""INSERT INTO customers (full_name, pan_number, dob, city, account_type)
        VALUES (%s,%s,%s,%s,%s) RETURNING id""",
        (name, f"ABCD{1000+i}E", "1985-01-01", 
         random.choice(["Mumbai","Pune","Bangalore"]),
         random.choice(["individual","corporate"])))
    cust_id = cur2.fetchone()[0]

    risk = random.choice(["low","low","medium","high"])
    score = {"low":20,"medium":55,"high":80}[risk]
    cur2.execute("""INSERT INTO kyc_verifications
        (customer_id, status, risk_score, risk_band, verified_at)
        VALUES (%s,%s,%s,%s, NOW() - INTERVAL '%s days')""",
        (cust_id, "flagged" if risk=="high" else "approved", score, risk, random.randint(0,30)))

    if risk == "high":
        cur2.execute("""INSERT INTO aml_alerts (customer_id, alert_type, severity)
            VALUES (%s,%s,%s)""",
            (cust_id, random.choice(["structuring","unusual_pattern"]),
             random.choice(["high","critical"])))

conn2.commit()
cur2.close()
conn2.close()

print("\n✅ ALL DONE! Your database is fully set up on 127.0.0.1 and ready for the AI!")