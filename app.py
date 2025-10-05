from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "secretkey"

# MySQL Config (update password if needed)
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'your_mysql_password'
app.config['MYSQL_DB'] = 'chatbox'

mysql = MySQL(app)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        mysql.connection.commit()
        cur.close()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE username=%s AND password=%s", (username, password))
        user = cur.fetchone()
        cur.close()
        if user:
            session['user_id'] = user[0]
            return redirect('/chatbox')
    return render_template('login.html')

@app.route('/chatbox', methods=['GET', 'POST'])
def chatbox():
    if 'user_id' not in session:
        return redirect('/login')
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, username FROM users WHERE id != %s", (session['user_id'],))
    friends = cur.fetchall()
    messages = []
    selected_friend = request.args.get('friend_id')
    if selected_friend:
        cur.execute("SELECT sender_id, message, timestamp FROM messages")

        messages = cur.fetchall()
    cur.close()
    return render_template('chatbox.html', friends=friends, messages=messages, selected_friend=selected_friend)

@app.route('/send_message', methods=['POST'])
def send_message():
    sender_id = session['user_id']
    receiver_id = request.form['receiver_id']
    message = request.form['message']
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO messages (sender_id, receiver_id, message) VALUES (%s, %s, %s)", (sender_id, receiver_id, message))
    mysql.connection.commit()
    cur.close()
    return redirect(f'/chatbox?friend_id={receiver_id}')

if __name__ == "__main__":
    app.run(debug=True)
