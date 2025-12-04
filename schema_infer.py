from decimal import Decimal
from bson import ObjectId

def get_mysql_type(value):
    if isinstance(value, bool):
        return "BOOLEAN"
    elif isinstance(value, int):
        return "BIGINT"
    elif isinstance(value, float) or isinstance(value, Decimal):
        return "DOUBLE"
    elif isinstance(value, str):
        return "TEXT"
    elif isinstance(value, dict):
        return "MAP"
    elif isinstance(value, list):
        return "LIST"
    elif isinstance(value, ObjectId):
        return "VARCHAR(24)"
    elif value is None:
        return "NULL"
    else:
        return "TEXT"

def infer_schema(items, root_table_name):
    """
    Infers schema from items.
    """
    tables = {}
    
    # MongoDB _id is always the PK
    root_pk_cols = ["_id"]

    # Initialize Root Table with PK
    tables[root_table_name] = {
        "columns": {},
        "pk": root_pk_cols,
        "fk": []
    }

    def register_col(table, col, type_str):
        if table not in tables:
             tables[table] = {"columns": {}, "pk": [], "fk": []}
        
        existing_type = tables[table]["columns"].get(col)
        if not existing_type:
            tables[table]["columns"][col] = type_str
        elif existing_type != type_str:
            # Type conflict resolution
            if type_str == "TEXT" or existing_type == "TEXT":
                tables[table]["columns"][col] = "TEXT"
            elif "DOUBLE" in [existing_type, type_str] and "TEXT" not in [existing_type, type_str]:
                tables[table]["columns"][col] = "DOUBLE"

    def scan_structure(current_items, table_name, parent_table=None, parent_pk_cols=None):
        if table_name not in tables:
            tables[table_name] = {"columns": {}, "pk": [], "fk": []}
            
            # If child table, add FK columns pointing to parent
            if parent_table and parent_pk_cols:
                fk_cols = []
                for p_col in parent_pk_cols:
                    fk_col_name = f"parent_{p_col}"
                    fk_col_name = f"parent_{p_col}"
                    
                    # Look up parent PK type
                    parent_pk_type = "VARCHAR(255)" # Default
                    if parent_table in tables and p_col in tables[parent_table]["columns"]:
                        parent_pk_type = tables[parent_table]["columns"][p_col]
                        # Strip AUTO_INCREMENT if present
                        parent_pk_type = parent_pk_type.replace(" AUTO_INCREMENT", "")
                    
                    tables[table_name]["columns"][fk_col_name] = parent_pk_type
                    fk_cols.append(fk_col_name)
                
                tables[table_name]["fk"].append({
                    "cols": fk_cols,
                    "ref_table": parent_table,
                    "ref_cols": parent_pk_cols
                })
                
                tables[table_name]["columns"]["_id"] = "INT AUTO_INCREMENT"
                tables[table_name]["pk"] = ["_id"]

        for item in current_items:
            if not isinstance(item, dict):
                # List of scalars
                register_col(table_name, "value", get_mysql_type(item))
                continue

            for key, val in item.items():
                val_type = get_mysql_type(val)
                
                if val_type == "MAP":
                    child_table = f"{table_name}_{key}"
                    curr_pk = tables[table_name]["pk"]
                    scan_structure([val], child_table, table_name, curr_pk)
                    
                elif val_type == "LIST":
                    child_table = f"{table_name}_{key}"
                    curr_pk = tables[table_name]["pk"]
                    scan_structure(val, child_table, table_name, curr_pk)
                else:
                    register_col(table_name, key, val_type)

    scan_structure(items, root_table_name)
    
    return tables
