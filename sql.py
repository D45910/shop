import sqlite3

def getConecton():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

conn = getConecton()
conn.execute('''ALTER TABLE users ADD COLUMN profileBg TEXT;''')
conn.commit()
conn.close()