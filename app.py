# here we receive the funcations.
import os

from cs50 import SQL
from flask import Flask, flash,redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

db = SQL("sqlite:///platform.db")

@app.route("/")
def home () :
    return render_template("home.html")



@app.route("/createaccount",methods=["GET", "POST"])
def createaccount () :
    if request.method== "GET" :
        return  render_template("createaccount.html")
    else :
        fullname = request.form.get("full_name")
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        if not fullname or not username or not password or not confirmation or password != confirmation :
            return render_template("createaccount.html",error="write the inputs again")

        hash=generate_password_hash(password)
        try :
          new_id = db.execute("INSERT INTO users (fullname,username,password) VALUES (?,?,?)",fullname,username,hash)
          session["user_id"] = new_id
        except ValueError :
              return render_template("createaccount.html",error="this name was writen")
        return redirect("/")



@app.route("/logout")
def logout () :
    session.clear()
    return redirect("/")




@app.route("/login",methods=["GET", "POST"])
def login () :
    session.clear()
    if request.method == "POST" :
       username = request.form.get("username")
       password = request.form.get("password")
       rows = db.execute("SELECT * FROM users WHERE username = ?", username)
       if not username or not password :
           return render_template("login.html", error="this inputs werenot here")
       if len(rows) != 1 or not check_password_hash(rows[0]["password"], password):
           return render_template("login.html")


       session["user_id"] = rows[0]["id"]
       return redirect("/")


    else :
        return render_template("login.html")



@app.route("/courses")
def courses () :
    courses = db.execute("SELECT * FROM courses")
    enrolled_ids = []
    if session.get("user_id") :
        rows = db.execute("SELECT course_id FROM enrollments WHERE user_id = ?", session["user_id"])
        for  row in rows :
            enrolled_ids.append(row["course_id"])

    return render_template("courses.html",courses=courses,enrolled_ids=enrolled_ids)





@app.route("/pay",methods=["GET", "POST"])
def pay () :
    if request.method == "GET" :
        if not session.get("user_id") :
            return redirect("/login")
        course_id = request.args.get("course_id")
        rows = db.execute("SELECT * FROM courses WHERE id = ?", course_id)
        return render_template("pay.html", course=rows[0])


    else :
        course_id = request.form.get("course_id")
        payment = request.form.get("payment_method")
        information = db.execute("SELECT * FROM courses WHERE id =  ?",course_id)
        amount = request.form.get("amount")
        if not payment or not amount :
            return render_template("pay.html",course=information[0])
        if int(amount) != information[0]['price'] :
            return render_template("pay.html",course=information[0])
        db.execute("INSERT INTO payments (price,course_id,user_id) VALUES (?,?,?)",amount,course_id,session["user_id"])
        db.execute("INSERT INTO enrollments (course_id,user_id) VALUES (?,?)",course_id,session["user_id"])
        return redirect("/")



@app.route("/aboutme")
def aboutme () :
    if not session.get("user_id") :
        return redirect("/login")
    user = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
    courses = db.execute("SELECT about_the_course,coursename,price,image,progress FROM enrollments JOIN courses ON courses.id = enrollments.course_id WHERE enrollments.user_id = ?", session["user_id"])
    return render_template("aboutme.html",users=user,courses=courses)




@app.route("/course",methods=["GET","POST"])
def course () :
    if not session.get("user_id") :
        return redirect("/login")
    if request.method == "GET" :
        course_id = request.args.get("id")
        enrollments = db.execute("SELECT course_id FROM enrollments WHERE user_id = ? AND course_id = ?", session["user_id"],course_id)
        if  len(enrollments) >= 1 :
            informations = db.execute("SELECT * FROM courses WHERE id = ?", course_id)
            return render_template("course.html", course=informations[0])
        else :
            return redirect("/courses")

    else :
        course_id = request.form.get("course_id")
        db.execute("UPDATE  enrollments SET progress = 100 WHERE user_id = ? AND course_id = ?", session["user_id"],course_id)
        return redirect("/aboutme")




@app.route("/aboutthedeveloper")
def aboutyousef () :
    return render_template("about_the_developer.html")



