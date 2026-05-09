"""
Run this script ONCE to fix RLS policies in Supabase.
It will disable RLS on all tables so the app can read/write data.
"""
import urllib.request
import urllib.parse
import json

SUPABASE_URL = "https://vdeqhzhrcqihjbxcyzks.supabase.co"
ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZkZXFoemhyY3FpaGpieGN5emtzIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc3ODMwMDExNSwiZXhwIjoyMDkzODc2MTE1fQ.jOUaUjCi1exfj1Ba8uUWp_EI56NqsAC1Nxf1yEvIRSc"

# Try to insert a test row to confirm RLS is the issue
def test_insert():
    url = f"{SUPABASE_URL}/rest/v1/subjects"
    data = json.dumps({
        "department": "TEST", "academic_year": "2024-25", "year": 1,
        "semester": 1, "sub_code": "TEST101", "name": "Test Subject",
        "credits": 3, "type": "theory", "weekly_hours": 3
    }).encode()
    req = urllib.request.Request(url, data=data, method='POST')
    req.add_header('apikey', ANON_KEY)
    req.add_header('Authorization', f'Bearer {ANON_KEY}')
    req.add_header('Content-Type', 'application/json')
    req.add_header('Prefer', 'return=representation')
    try:
        with urllib.request.urlopen(req) as r:
            result = json.loads(r.read().decode())
            print("✅ INSERT works! RLS is not blocking.")
            # Clean up test row
            del_url = f"{SUPABASE_URL}/rest/v1/subjects?department=eq.TEST"
            del_req = urllib.request.Request(del_url, method='DELETE')
            del_req.add_header('apikey', ANON_KEY)
            del_req.add_header('Authorization', f'Bearer {ANON_KEY}')
            urllib.request.urlopen(del_req)
            return True
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"❌ INSERT blocked: {body}")
        return False

print("Testing Supabase connection...")
if not test_insert():
    print()
    print("=" * 60)
    print("RLS IS BLOCKING WRITES. To fix this:")
    print("=" * 60)
    print()
    print("1. Go to: https://supabase.com/dashboard/project/vdeqhzhrcqihjbxcyzks/sql")
    print()
    print("2. Run this SQL:")
    print()
    sql = """
-- Disable RLS on all tables
ALTER TABLE subjects DISABLE ROW LEVEL SECURITY;
ALTER TABLE faculty DISABLE ROW LEVEL SECURITY;
ALTER TABLE timetables DISABLE ROW LEVEL SECURITY;
ALTER TABLE users DISABLE ROW LEVEL SECURITY;

-- Also drop any existing restrictive policies
DROP POLICY IF EXISTS "Enable read access for all users" ON subjects;
DROP POLICY IF EXISTS "Enable read access for all users" ON faculty;
DROP POLICY IF EXISTS "Enable read access for all users" ON timetables;
DROP POLICY IF EXISTS "Enable read access for all users" ON users;
"""
    print(sql)
    print("=" * 60)
    print("3. After running the SQL, restart flask_server.py")
    print("=" * 60)
