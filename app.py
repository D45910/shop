from werkzeug.utils import secure_filename
from datetime import datetime
from flask import *
import sqlite3
import os

app = Flask(__name__)

app.config['SECRET_KEY'] = 'D45910'
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'uploads')

def getConecton():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    login = session.get('login')
    conn = getConecton()
    games = conn.execute('SELECT * FROM games ORDER BY RANDOM() LIMIT 6').fetchall()
    
    conn.close()
    return render_template('index.html', login=login, games=games)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login = request.form['login']
        password = request.form['password']
        conn = getConecton()
        user = conn.execute('SELECT * FROM users WHERE login = ? AND password = ?', (login, password)).fetchone()
        if user:
            session['login'] = user['login']
            return redirect(url_for('index'))
        else:
            flash("Неправильний логін або пароль")
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('login', None)
    return redirect(url_for('index'))

@app.route('/signup', methods=['GET', 'POST'])

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == "POST":
        login = request.form['login']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        if password != confirm_password:
            flash("Паролі не співпадають")
            return redirect(url_for('signup'))
        
        conn = getConecton()
        user = conn.execute('SELECT * FROM users WHERE login = ?', (login,)).fetchone()
        if user:
            flash("Такий логін уже існує")
            conn.close()
            return redirect(url_for('signup'))
        
        registration_date = datetime.now().strftime('%Y-%m-%d')
        conn.execute('INSERT INTO users (login, password, registration_date) VALUES (?, ?, ?)', 
                     (login, password, registration_date))
        conn.commit()
        conn.close()
        
        flash("Реєстрація успішна")
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    login = session.get('login')
    conn = getConecton()
    user = conn.execute('SELECT * FROM users WHERE login = ?', (login,)).fetchone()

    if request.method == 'POST':
        file = request.files['avatar']
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.static_folder, 'uploads', filename))
            conn.execute('UPDATE users SET userImage = ? WHERE login = ?', (filename, login))
            conn.commit()
            flash("Аватарка успішно оновлена.")

        
    conn.close()
    
    return render_template('profile.html', user=user)


@app.route('/game/<int:game_id>')
def game_detail(game_id):
    conn = getConecton()
    game = conn.execute('SELECT * FROM games WHERE id = ?', (game_id,)).fetchone()
    conn.close()
    return render_template('game.html', game=game)

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        file = request.files['file']
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            flash('Файл успішно завантажено')
            return redirect(url_for('index'))
    return render_template('upload.html')

@app.route('/download/<filename>')
def download_file(filename):
    login = session.get('login')
    if not login:
        flash("Будь ласка, увійдіть або зареєструйтеся, щоб завантажити файл.")
        return redirect(url_for('login'))
    
    conn = getConecton()
    conn.execute('UPDATE users SET gamesDownloaded = gamesDownloaded + 1 WHERE login = ?', (login,))
    conn.commit()
    conn.close()
    
    return send_from_directory('static/files', filename, as_attachment=True)


@app.route('/search_suggestions', methods=['GET'])
def search_suggestions():
    query = request.args.get('q')
    conn = getConecton()
    games = conn.execute('SELECT id, name FROM games WHERE name LIKE ?', ('%' + query + '%',)).fetchall()
    conn.close()
    suggestions = [{'id': game['id'], 'name': game['name']} for game in games]
    return jsonify(suggestions)

if __name__ == '__main__':
    app.run()