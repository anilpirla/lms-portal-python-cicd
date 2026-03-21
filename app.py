from flask import Flask, render_template, request, redirect, session
from database import get_db_connection

import random
import string
import time
import bcrypt

from flask import jsonify

from flask_mail import Mail, Message
from flask import flash




app = Flask(__name__)
app.secret_key = "secretkey"


@app.route("/")
def index():
    return render_template("index.html")


# Registration Route
@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        firstname = request.form["firstname"]
        lastname = request.form["lastname"]
        email = request.form["email"]
        mobile = request.form["mobile"]
        address = request.form["address"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        query = """INSERT INTO users
        (firstname, lastname, email, mobile, address, password)
        VALUES (%s,%s,%s,%s,%s,%s)"""

        cursor.execute(query,(firstname,lastname,email,mobile,address,password))

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# Login Route
@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM users WHERE email=%s AND password=%s"

        cursor.execute(query,(email,password))

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            session["user"] = user[1]
            return redirect("/dashboard")

        else:
            return "Invalid email or password"

    return render_template("login.html")


# Dashboard Route
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM courses")

    courses = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        name=session["user"],
        courses=courses
    )


# LogoutRoute


@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/login")


# CourseRoute

@app.route("/course/<int:course_id>")
def course_page(course_id):

    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM course_content WHERE course_id=%s"

    cursor.execute(query,(course_id,))

    content = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("course.html", content=content)


# EmailConfiguration

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USERNAME'] = 'anilpirla224@gmail.com'
app.config['MAIL_PASSWORD'] = 'wzxindqirzsxjeiw'
app.config['MAIL_USE_TLS'] = True

mail = Mail(app)

# Generate Random CAPTCHA

def generate_captcha():
    characters = string.ascii_uppercase + string.digits
    captcha = ''.join(random.choice(characters) for i in range(5))
    return captcha


# Forgot Password Route

@app.route("/forgot_password", methods=["GET","POST"])
def forgot_password():

    if request.method == "POST":

        email = request.form["email"]
        user_captcha = request.form["captcha"]

        if user_captcha != session.get("captcha"):
            return "Captcha incorrect"

        otp = random.randint(1000,9999)

        session["otp"] = str(otp)
        session["email"] = email
        session["otp_time"] = time.time()

        msg = Message(
            "LMS Password Reset OTP",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email]
        )

        msg.body = f"Your OTP is {otp}"

        mail.send(msg)

        return redirect("/verify_otp")

    captcha = generate_captcha()
    session["captcha"] = captcha

    return render_template("forgot_password.html", captcha=captcha)


# OTP Verification

@app.route("/verify_otp", methods=["GET","POST"])
def verify_otp():

    if request.method == "POST":

        user_otp = request.form["otp"]

        if time.time() - session["otp_time"] > 180:
            return "OTP expired"

        if user_otp == session.get("otp"):
            return redirect("/reset_password")

        else:
            return "Invalid OTP"

    return render_template("verify_otp.html")

# Reset Password Route

@app.route("/reset_password", methods=["GET","POST"])
def reset_password():

    if "email" not in session:
        return redirect("/forgot_password")

    if request.method == "POST":

        print("Reset email:", session.get("email"))   # 👈 ADD THIS LINE HERE

        password = request.form["password"]
        email = session["email"]

        conn = get_db_connection()
        cursor = conn.cursor()

        query = "UPDATE users SET password=%s WHERE email=%s"
        cursor.execute(query,(password,email))

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/login")

    return render_template("reset_password.html")


# CaptchRefresh Route

@app.route("/refresh_captcha")
def refresh_captcha():

    captcha = generate_captcha()
    session["captcha"] = captcha

    return jsonify({"captcha": captcha})



# ChangepasswordPageRoute


@app.route("/change_password", methods=["GET","POST"])
def change_password():

    if request.method == "POST":

        email = request.form["email"]
        old_password = request.form["old_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        if new_password != confirm_password:
            return "New passwords do not match"

        conn = get_db_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM users WHERE email=%s AND password=%s"
        cursor.execute(query,(email,old_password))

        user = cursor.fetchone()

        if user:

            update_query = "UPDATE users SET password=%s WHERE email=%s"
            cursor.execute(update_query,(new_password,email))

            conn.commit()

            cursor.close()
            conn.close()

            return redirect("/login")

        else:
            return "Old password incorrect"

    return render_template("change_password.html")





# 🔹 Run Flask App (must be last)
if __name__ == "__main__":
    app.run(debug=True)