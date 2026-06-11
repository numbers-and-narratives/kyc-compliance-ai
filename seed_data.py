# seed_data.py
import psycopg2
import random
import os
from dotenv import load_dotenv

# Load variables from the .env file
load_dotenv()

# Connect using individual parameters (this safely handles special characters in passwords)
conn = psycopg2.connect(
    host="localhost",
    port="5432",
    dbname="KYC_DB",
    user="postgres",
    password=os.getenv("DB_PASSWORD")
)
cur = conn.cursor()

names = [
    "Priya Sharma", "Rahul Mehta", "Anita Desai", "Suresh Kumar", "Kavita Patel",
    "Arjun Singh", "Deepika Nair", "Vikram Bose", "Sunita Rao", "Manoj Gupta"
]

print("Inserting data... please wait.")

for i, name in enumerate(names):
    # 1. Insert Customer and get the generated ID back
    cur.execute("""
        INSERT INTO customers (full_name, pan_number, dob, city, account_type)
        VALUES (%s, %s, %s, %s, %s) RETURNING id
    """, (
        name, 
        f"ABCD{1000+i}E", 
        "1985-01-01", 
        random.choice(["Mumbai", "Pune", "Bangalore"]),
        random.choice(["individual", "corporate"])
    ))
    
    # Fetch the newly created customer ID
    cust_id = cur.fetchone()[0]

    # 2. Insert KYC Verification record
    risk = random.choice(["low", "low", "medium", "high"])
    score = {"low": 20, "medium": 55, "high": 80}[risk]
    
    cur.execute("""
        INSERT INTO kyc_verifications (customer_id, status, risk_score, risk_band, verified_at)
        VALUES (%s, %s, %s, %s, NOW() - INTERVAL '%s days')
    """, (
        cust_id, 
        "flagged" if risk == "high" else "approved", 
        score, 
        risk, 
        random.randint(0, 30)
    ))

    # 3. If high risk, add an AML Alert
    if risk == "high":
        cur.execute("""
            INSERT INTO aml_alerts (customer_id, alert_type, severity)
            VALUES (%s, %s, %s)
        """, (
            cust_id, 
            random.choice(["structuring", "unusual_pattern"]),
            random.choice(["high", "critical"])
        ))

# Save changes to the database
conn.commit()
cur.close()
conn.close()

print("✅ Seed data inserted successfully into KYC_DB!")