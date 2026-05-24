from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "my_super_secret_key"


# ---------------- DATABASE SETUP ---------------- #

def init_db():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    # USERS TABLE
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    ''')

    # TASKS TABLE
    cur.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'pending'
        )
    ''')

    conn.commit()
    conn.close()


init_db()


# ---------------- REGISTER ---------------- #

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cur = conn.cursor()

        # CHECK EXISTING EMAIL
        cur.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        existing_user = cur.fetchone()

        if existing_user:
            conn.close()
            return "⚠️ Email already exists. Try logging in."

        # INSERT USER
        cur.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')


# ---------------- LOGIN ---------------- #

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cur.fetchone()

        conn.close()

        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]

            return redirect('/dashboard')

        else:
            return "❌ Invalid Email or Password"

    return render_template('login.html')


# ---------------- DASHBOARD ---------------- #

@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    # FETCH USER TASKS
    cur.execute(
        "SELECT * FROM tasks WHERE user_id=?",
        (session['user_id'],)
    )

    tasks = cur.fetchall()

    conn.close()

    return render_template('dashboard.html', tasks=tasks)


# ---------------- ADD TASK ---------------- #

@app.route('/add_task', methods=['POST'])
def add_task():

    if 'user_id' not in session:
        return redirect('/login')

    title = request.form['title']
    description = request.form['description']

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO tasks (user_id, title, description) VALUES (?, ?, ?)",
        (session['user_id'], title, description)
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# ---------------- DELETE TASK ---------------- #

@app.route('/delete_task/<int:task_id>')
def delete_task(task_id):

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM tasks WHERE id=? AND user_id=?",
        (task_id, session['user_id'])
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# ---------------- UPDATE STATUS ---------------- #

@app.route('/update_status/<int:task_id>')
def update_status(task_id):

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute(
        "SELECT status FROM tasks WHERE id=? AND user_id=?",
        (task_id, session['user_id'])
    )

    task = cur.fetchone()

    if task:

        if task[0] == 'pending':
            new_status = 'done'
        else:
            new_status = 'pending'

        cur.execute(
            "UPDATE tasks SET status=? WHERE id=? AND user_id=?",
            (new_status, task_id, session['user_id'])
        )

        conn.commit()

    conn.close()

    return redirect('/dashboard')


# ---------------- LOGOUT ---------------- #

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')


# ---------------- RUN APP ---------------- #

if __name__ == '__main__':
    app.run(debug=True, port=5001)