from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = 'secret123'

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="vivin",
    database="livestock_db"
)

cursor = db.cursor(dictionary=True)

# ---------------- LOGIN ----------------
@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email,password))
        user = cursor.fetchone()

        if user:
            session['user_id'] = user['id']
            session['role'] = user['role']

            if user['role'] == 'farmer':
                return redirect('/farmer')
            elif user['role'] == 'doctor':
                return redirect('/doctor')
            else:
                return redirect('/admin')
    return render_template('login.html')

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        cursor.execute(
            "INSERT INTO users (name,email,password,role) VALUES (%s,%s,%s,%s)",
            (name,email,password,role)
        )
        db.commit()
        return redirect('/')
    return render_template('register.html')

# ---------------- FARMER ----------------
@app.route('/farmer')
def farmer():
    return render_template('farmer_home.html')

# ---------------- BOOK APPOINTMENT ----------------
@app.route('/book', methods=['GET','POST'])
def book():
    cursor.execute("SELECT * FROM users WHERE role='doctor'")
    doctors = cursor.fetchall()

    if request.method == 'POST':
        doctor_id = request.form['doctor']
        date = request.form['date']
        time = request.form['time']

        cursor.execute(
            "INSERT INTO appointments (farmer_id,doctor_id,appointment_date,appointment_time) VALUES (%s,%s,%s,%s)",
            (session['user_id'], doctor_id, date, time)
        )
        db.commit()
        return redirect('/farmer')

    return render_template('book_appointment.html', doctors=doctors)

# ---------------- DISEASE PREDICTION ----------------
@app.route('/predict', methods=['GET','POST'])
def predict():
    result = None
    if request.method == 'POST':
        file = request.files['image']
        path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(path)
        result = "Animal seems Healthy (Dummy Prediction)"
    return render_template('disease_prediction.html', result=result)

# ---------------- DOCTOR ----------------
@app.route('/doctor')
def doctor():
    cursor.execute("""
        SELECT users.name, appointments.appointment_date, appointments.appointment_time
        FROM appointments
        JOIN users ON appointments.farmer_id = users.id
        WHERE appointments.doctor_id=%s
    """, (session['user_id'],))
    data = cursor.fetchall()
    return render_template('doctor_home.html', data=data)

# ---------------- ADMIN ----------------
@app.route('/admin')
def admin():
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    cursor.execute("""
        SELECT u1.name AS farmer, u2.name AS doctor, appointment_date, appointment_time
        FROM appointments
        JOIN users u1 ON appointments.farmer_id=u1.id
        JOIN users u2 ON appointments.doctor_id=u2.id
    """)
    appointments = cursor.fetchall()

    return render_template('admin_home.html', users=users, appointments=appointments)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
