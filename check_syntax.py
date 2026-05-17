#!/usr/bin/env python3
import ast
import sys

def check_syntax(file_path):
    """Check if a Python file has correct syntax"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source = f.read()
        ast.parse(source)
        return True, None
    except SyntaxError as e:
        return False, str(e)

# Check main files
files = [
    "utils/ui/main_window.py",
    "models.py",
    "database.py"
]

print("Checking syntax...")
all_ok = True
for file in files:
    ok, error = check_syntax(file)
    if ok:
        print(f"  ✓ {file}")
    else:
        print(f"  ✗ {file}: {error}")
        all_ok = False

if all_ok:
    print("\n✓ All files are syntactically correct!")
    sys.exit(0)
else:
    print("\n✗ Some files have syntax errors")
    sys.exit(1)
