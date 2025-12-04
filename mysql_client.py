import mysql.connector
import os
from bson import ObjectId

def get_connection(db_name=None):
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "root"),
        database=db_name
    )

def create_tables(db_name, schema):
    """
    Creates tables in MySQL based on the inferred schema.
    """
    conn = get_connection(db_name)
    cursor = conn.cursor()
    
    # Disable FK checks to avoid ordering issues during creation
    cursor.execute("SET FOREIGN_KEY_CHECKS=0;")
    
    for table_name, table_def in schema.items():
        cols = []
        for col_name, col_type in table_def["columns"].items():
            cols.append(f"`{col_name}` {col_type}")
        
        # PK
        if table_def["pk"]:
            pk_str = ", ".join([f"`{k}`" for k in table_def["pk"]])
            cols.append(f"PRIMARY KEY ({pk_str})")
        
        # FK
        for fk in table_def["fk"]:
            fk_cols = ", ".join([f"`{k}`" for k in fk["cols"]])
            ref_cols = ", ".join([f"`{k}`" for k in fk["ref_cols"]])
            cols.append(f"FOREIGN KEY ({fk_cols}) REFERENCES `{fk['ref_table']}` ({ref_cols})")
            
        # Drop table if exists to ensure fresh migration
        cursor.execute(f"DROP TABLE IF EXISTS `{table_name}`;")
        
        create_stmt = f"CREATE TABLE `{table_name}` ({', '.join(cols)});"
        # print(f"Executing: {create_stmt}")
        cursor.execute(create_stmt)
        
    cursor.execute("SET FOREIGN_KEY_CHECKS=1;")
    conn.commit()
    cursor.close()
    conn.close()

def insert_data(db_name, schema, items, root_table_name):
    """
    Inserts data into MySQL tables recursively.
    """
    conn = get_connection(db_name)
    cursor = conn.cursor()
    
    def insert_recursive(current_items, table_name, parent_pk_vals=None):
        # parent_pk_vals: dict { 'parent_col_name': value }
        
        table_def = schema.get(table_name)
        if not table_def: return

        for item in current_items:
            # Prepare row data
            row_data = {}
            children_to_process = [] # list of (child_table_name, child_items)
            
            # If item is scalar (from list), it has 'value'
            if not isinstance(item, dict):
                row_data['value'] = item
            else:
                for key, val in item.items():
                    if isinstance(val, dict):
                        children_to_process.append((f"{table_name}_{key}", [val]))
                    elif isinstance(val, list):
                        children_to_process.append((f"{table_name}_{key}", val))
                    elif isinstance(val, ObjectId):
                        row_data[key] = str(val)
                    else:
                        row_data[key] = val
            
            # Add parent FKs
            if parent_pk_vals:
                for p_col, p_val in parent_pk_vals.items():
                    # Map parent col to this table's FK col
                    # We used convention `parent_{p_col}` in schema_infer
                    row_data[f"parent_{p_col}"] = str(p_val) if isinstance(p_val, ObjectId) else p_val
            
            # Insert into current table
            if row_data:
                cols = list(row_data.keys())
                vals = list(row_data.values())
                placeholders = ", ".join(["%s"] * len(vals))
                col_names = ", ".join([f"`{c}`" for c in cols])
                
                sql = f"INSERT INTO `{table_name}` ({col_names}) VALUES ({placeholders})"
                cursor.execute(sql, vals)
                
                # Get PK of inserted row for children
                current_pk_vals = {}
                # Check if _id is actually AUTO_INCREMENT
                id_col_type = table_def["columns"].get("_id", "")
                if "_id" in table_def["pk"] and "AUTO_INCREMENT" in id_col_type:
                    last_id = cursor.lastrowid
                    current_pk_vals["_id"] = last_id
                else:
                    # Natural PK (including root table _id which is VARCHAR)
                    for pk_col in table_def["pk"]:
                        current_pk_vals[pk_col] = row_data.get(pk_col)
                
                # Process children
                for child_table, child_items in children_to_process:
                    insert_recursive(child_items, child_table, current_pk_vals)

    insert_recursive(items, root_table_name)
    conn.commit()
    cursor.close()
    conn.close()
