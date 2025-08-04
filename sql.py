import sqlite3

def getConecton():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

conn = getConecton()
conn.execute('''
    INSERT INTO games (name, image_url, developer, description, download_link) 
    VALUES (?, ?, ?, ?, ?)
''', (
    'Detroit Become Human',
    'detroit.jpg',
    'Quantic Dream',
    'Detroit: Become Human передає долю людства та андроїдів у ваші руки, переносячи вас у недалеке майбутнє, де машини стали розумнішими за людей. Кожен ваш вибір впливає на результат гри, з однією з найбільш складно розгалужених історій, коли-небудь створених.',
    'abc'
))
conn.commit()
conn.close()