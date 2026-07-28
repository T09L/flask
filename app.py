import os
from flask import Flask, render_template, redirect, request, session,g
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect("components.db")
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

@app.route("/")
def first():
    db=get_db()
    s =db.execute("SELECT * FROM share").fetchone()
    return render_template("share.html",s=s)


@app.route("/info/<int:id>/<name>")
def info(id,name):
    db = get_db()
    n = db.execute("SELECT * FROM info WHERE id = ?",(id,)).fetchone()

    if n is None:
        return "This components does not exist",404

    return render_template("info.html",n=n)

@app.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()
    if not q:
        return {"result": []}
    db =get_db()
    row = db.execute(
        "SELECT review, route,id FROM info WHERE review LIKE ? LIMIT 8",
        ('%' + q + '%',)
    ).fetchall()

    result = [{"id":r["id"], "review": r["review"], "route": r["route"]} for r in row]

    return {"result": result}

@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete(id):
    db=get_db()

    n = db.execute("SELECT * FROM info WHERE id = ?", (id,)).fetchone()

    if n is None:
        return "Not Found", 404

    if n["user_id"] != session.get("user_id"):
        return "You are not allowed to enter", 403

    db.execute("DELETE FROM info WHERE id = ?",(id,))
    db.commit()
    return redirect("/")

@app.route("/edit/<int:id>",methods=["GET","POST"])
@login_required
def edit(id):

    db = get_db()

    n = db.execute("SELECT * FROM info WHERE id = ?", (id,)).fetchone()

    if n is None:
        return "Not Found", 404

    if n["user_id"] != session.get("user_id"):
        return "You are not allowed to Enter", 403

    if request.method == "POST":
       words=request.form.get("words")
       review=request.form.get("review")
       db.execute("UPDATE info SET words = ?, review = ? where id = ?",(words, review, id))
       db.commit()
       return redirect("/")

    return render_template("edit.html",n=n)


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        name =request.form.get("name").strip()
        password =request.form.get("password")
        password1= request.form.get("password1")

        if not name or not password or not password1:
            return render_template("register.html",mistake="Fill in all the fields")

        if password != password1:
            return render_template("register.html",mistake="Passwords do not match")

        h = generate_password_hash(password)

        try:
            db = get_db()
            cur=db.execute("INSERT INTO users (name,password_hash) VALUES (?,?) ", (name,h))
            db.commit()
            session["user_id"] = cur.lastrowid
            return redirect("/")

        except sqlite3.IntegrityError:
            return render_template("register.html",mistake="This user already exists")

    return render_template("register.html")


@app.route("/login",methods=["GET", "POST"])
def login():

    if request.method == "POST":
        name = request.form.get("name").strip()
        password = request.form.get("password")

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE name = ?",(name,)).fetchone()


        if  user is None  or not check_password_hash(user["password_hash"],password):
            return render_template("login.html",mistake="Incorrect username or password")

        session["user_id"] = user["id"]
        return redirect("/")

    return render_template("login.html")


@app.route("/add",methods=["GET","POST"])
@login_required
def add():
    if request.method == "POST":
        words = request.form.get("words").strip()
        review = request.form.get("review").strip()

        route = words.lower().replace(" ", "-")

        db = get_db()
        db.execute("INSERT INTO info (route,words,review,user_id) VALUES (?,?,?,?)",
                   (route,words,review,session.get("user_id")))
        db.commit()
        return redirect("/")
    return render_template("add.html")




