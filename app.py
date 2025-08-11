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
    games = conn.execute('SELECT * FROM games ORDER BY RANDOM() LIMIT 10').fetchall()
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

@app.route('/profile', methods=['GET'])
def profile():
    login = session.get('login')
    if not login:
        flash("Будь ласка, увійдіть у систему.")
        return redirect(url_for('login'))

    conn = getConecton()
    user = conn.execute('SELECT * FROM users WHERE login = ?', (login,)).fetchone()
    conn.close()

    bg_image = user['profileBg'] if user['profileBg'] else 'default_bg.png'
    bg_url = url_for('static', filename='uploads/' + bg_image)

    return render_template('profile.html', user=user, bg_url=bg_url)

@app.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    login = session.get('login')
    if not login:
        flash("Будь ласка, увійдіть у систему.")
        return redirect(url_for('login'))

    conn = getConecton()
    user = conn.execute('SELECT * FROM users WHERE login = ?', (login,)).fetchone()

    if request.method == 'POST':
        new_login = request.form['login']
        
        avatar_file = request.files.get('avatar')
        if avatar_file and avatar_file.filename:
            avatar_filename = secure_filename(avatar_file.filename)
            avatar_file.save(os.path.join(app.static_folder, 'uploads', avatar_filename))
        else:
            avatar_filename = user['userImage']

        bg_file = request.files.get('profile_bg')
        if bg_file and bg_file.filename:
            bg_filename = secure_filename(bg_file.filename)
            bg_file.save(os.path.join(app.static_folder, 'uploads', bg_filename))
        else:
            bg_filename = user['profileBg']

        conn.execute("""
            UPDATE users SET login = ?, userImage = ?, profileBg = ? WHERE login = ?
        """, (new_login, avatar_filename, bg_filename, login))
        conn.commit()
        conn.close()

        session['login'] = new_login

        flash("Профіль успішно оновлено.")
        return redirect(url_for('profile'))

    conn.close()
    return render_template('edit_profile.html', user=user)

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
