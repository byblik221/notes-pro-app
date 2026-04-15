import os
import json
import hashlib
import pytest

def test_password_hash():
    pwd = "secure_password_123"
    hashed = hashlib.sha256(pwd.encode()).hexdigest()
    assert len(hashed) == 64
    assert hashed != pwd

def test_database_structure():
    db_file = "test_db.json"
    data = {"test_user": {"password": "hash123", "notes": []}}
    with open(db_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    with open(db_file, "r", encoding="utf-8") as f:
        loaded = json.load(f)
    assert loaded["test_user"]["password"] == "hash123"
    assert isinstance(loaded["test_user"]["notes"], list)
    os.remove(db_file)
