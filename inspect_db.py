import sqlite3

conn = sqlite3.connect('expenses.db')
cur = conn.cursor()
print(cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())
print(cur.execute("SELECT * FROM expenses").fetchall())
conn.close()
