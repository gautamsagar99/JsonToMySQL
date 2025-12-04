import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from schema_infer import infer_schema
import json
from bson import ObjectId

class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        return json.JSONEncoder.default(self, o)

def test_inference():
    items = [
        {
            "_id": ObjectId(),
            "name": "Item 1",
            "details": {
                "color": "red",
                "dimensions": {"w": 10, "h": 20}
            },
            "tags": ["a", "b"]
        }
    ]
    
    schema = infer_schema(items, "TestCollection")
    print(json.dumps(schema, indent=2, cls=JSONEncoder))

if __name__ == "__main__":
    test_inference()
