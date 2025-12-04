import os
import sys
from dotenv import load_dotenv
import mongo_client
import schema_infer
import mysql_client

def main():
    load_dotenv()
    
    # Configuration
    mongo_db_name = os.getenv("MONGO_DB_NAME")
    mongo_collection_name = os.getenv("MONGO_COLLECTION_NAME")
    mysql_db_name = os.getenv("MYSQL_DB_NAME")
    
    if not mongo_db_name or not mongo_collection_name or not mysql_db_name:
        print("Error: Please set MONGO_DB_NAME, MONGO_COLLECTION_NAME, and MYSQL_DB_NAME in .env file")
        sys.exit(1)

    print(f"Starting migration from MongoDB collection '{mongo_collection_name}' to MySQL database '{mysql_db_name}'...")

    # 1. Fetch Data from MongoDB
    print("Fetching data from MongoDB...")
    items = mongo_client.get_documents(mongo_db_name, mongo_collection_name)
    print(f"Fetched {len(items)} documents.")

    if not items:
        print("No data found. Exiting.")
        return

    # 2. Infer Schema
    print("Inferring schema...")
    # MongoDB doesn't have a strict key schema like DynamoDB, but _id is always the PK.
    # We can pass a dummy key schema or adapt infer_schema.
    schema = schema_infer.infer_schema(items, mongo_collection_name)
    
    # 3. Create Tables in MySQL
    print("Creating tables in MySQL...")
    mysql_client.create_tables(mysql_db_name, schema)

    # 4. Insert Data
    print("Inserting data...")
    mysql_client.insert_data(mysql_db_name, schema, items, mongo_collection_name)

    print("Migration completed successfully.")

if __name__ == "__main__":
    main()
