# MongoDB to MySQL Migration Tool

This tool migrates data from a MongoDB collection to a MySQL database. It automatically infers the schema from the MongoDB documents, including handling nested objects and lists by creating separate relational tables.

## Features
- **Schema Inference**: Scans MongoDB documents to detect columns and types.
- **Relational Mapping**: 
    - Nested Maps -> Child Tables (1:1/1:N)
    - Lists -> Child Tables (1:N)
    - Preserves `_id` as Primary Key and creates Foreign Keys.
- **Data Migration**: Automatically creates tables and inserts data.

## Prerequisites
- Python 3.8+
- MySQL Database
- MongoDB Server

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configuration**:
   Create a `.env` file in the project root with the following variables:
   ```ini
   # MongoDB Configuration
   MONGO_URI=mongodb://localhost:27017/
   MONGO_DB_NAME=YourDatabase
   MONGO_COLLECTION_NAME=YourCollection

   # MySQL Configuration
   MYSQL_HOST=localhost
   MYSQL_USER=root
   MYSQL_PASSWORD=your_password
   MYSQL_DB_NAME=target_database_name
   ```

## Usage

Run the migration script:
```bash
python main.py
```

## How it Works
1. **Fetch**: Scans the entire MongoDB collection.
2. **Infer**: Analyzes the structure of all documents to build a relational schema.
   - Root items map to the main table.
   - Nested objects (Maps) and Lists map to child tables with Foreign Keys (`parent__id`).
3. **Create**: Generates `CREATE TABLE` statements and executes them in MySQL.
4. **Insert**: Inserts data recursively, maintaining referential integrity.
