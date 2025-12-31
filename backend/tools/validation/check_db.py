import sqlite3

conn = sqlite3.connect('homerview_ai.db')
tables = [t[0] for t in conn.execute('SELECT name FROM sqlite_master WHERE type="table" ORDER BY name').fetchall()]

print('\n✅ Database Migration Successful!')
print('\nTables created:')
for t in tables:
    print(f'  ✓ {t}')

print(f'\nTotal: {len(tables)} tables')

# Check transformations table columns
print('\n📊 Transformations table columns:')
cursor = conn.execute('PRAGMA table_info(transformations)')
for col in cursor.fetchall():
    print(f'  • {col[1]} ({col[2]})')

conn.close()
