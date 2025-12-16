#!/usr/bin/env python3
import requests
import sys

if len(sys.argv) != 3:
    print("Usage: python quick_add.py <username> <password>")
    sys.exit(1)

username, password = sys.argv[1], sys.argv[2]

response = requests.post(
    "http://localhost:8000/add-user",
    json={"username": username, "password": password}
)

if response.status_code == 200:
    print(f"✅ User '{username}' added successfully!")
else:
    print(f"❌ Error: {response.status_code} - {response.text}")