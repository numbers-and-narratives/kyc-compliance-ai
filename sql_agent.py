print("🚨🚨🚨 SUCCESS! THE NEW FOOLPROOF CODE IS NOW RUNNING! 🚨🚨🚨")

import os
import re
import psycopg2
from dotenv import load_dotenv
from sqlalchemy import create_engine

from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

def get_db():
    def get_raw_connection():
        return psycopg2.connect(
            host="127.0.0.1", port="5432", dbname="kyc_db",
            user="postgres", password="Avantika@2002" 
        )
    engine = create_engine("postgresql+psycopg2://", creator=get_raw_connection)
    return SQLDatabase(engine)

def query_database(question: str) -> dict:
    try:
        db = get_db()
        schema_info = db.get_table_info()
        
        llm = ChatGroq(
            model="llama-3.3-70b-versatile", 
            temperature=0,
            groq_api_key=os.getenv("GROQ_API_KEY")
        )
        
        system_prompt = f"""You are an expert PostgreSQL assistant.
Here is the EXACT schema of the database:
{schema_info}

CRITICAL RULES:
1. ONLY use the tables and columns listed in the schema above.
2. The ONLY valid tables are: customers, kyc_verifications, transactions, aml_alerts.
3. NEVER hallucinate tables like 'orders', 'products', or 'customer_risk_profile'.
4. Output ONLY the raw SQL query. No markdown, no explanations.
"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}")
        ])
        
        # Modern LCEL Chain (No langchain.chains required)
        sql_chain = prompt | llm | StrOutputParser()
        
        generated_sql = sql_chain.invoke({"input": question})
        generated_sql = re.sub(r'^```sql\s*|\s*```$', '', generated_sql.strip(), flags=re.MULTILINE)
        print(f"✅ Generated SQL: {generated_sql}")
        
        result = db.run(generated_sql)
        print(f"✅ Database Result: {result}")
        
        explanation_prompt = f"""The user asked: "{question}"
The SQL query executed was: {generated_sql}
The database returned this result: {result}
Explain the result in plain, professional English for a compliance officer."""
        
        final_answer = llm.invoke(explanation_prompt).content
        
        return {"answer": final_answer, "sql_query": generated_sql, "error": None}
        
    except Exception as e:
        return {"answer": "I encountered an error processing your request.", "sql_query": "", "error": str(e)}