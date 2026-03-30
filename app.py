from flask import Flask,render_template,request,redirect,session
import sqlite3
app=Flask(__name__)
app.secret_key="secret"
conn=sqlite3.connect("todo.db")
c=conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,username TEXT,password TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,task TEXT,deadline TEXT)''')
conn.commit()
conn.close()
@app.route("/",methods=["GET","POST"])
def login():
    if request.method=="POST":
        username=request.form.get("username")
        password=request.form.get("password")
        conn=sqlite3.connect("todo.db")
        c=conn.cursor()
        c.execute("SELECT*FROM users WHERE username=? AND password=?",(username,password))
        user=c.fetchone()
        conn.close()
        if user:
            session["user_id"]=user[0]
            return redirect("/dashboard")
        else:
            return "Invalid Login"
    return render_template("login.html")
@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        username=request.form.get("username")
        password=request.form.get("password")
        conn=sqlite3.connect("todo.db")
        c=conn.cursor()
        c.execute("INSERT INTO users(username,password)VALUES(?,?)",(username,password)) 
        conn.commit()
        conn.close()
        return redirect("/")
    return render_template("register.html")
@app.route("/dashboard",methods=["GET","POST"]) 
def dashboard():
    if "user_id" not in session:
        return redirect("/")
    conn=sqlite3.connect("todo.db")
    c=conn.cursor()
    if request.method=="POST":
        task=request.form.get("task")
        deadline=request.form.get("deadline")
        c.execute("INSERT INTO tasks(user_id,task,deadline)VALUES(?,?,?)",(session["user_id"],task,deadline)) 
        conn.commit()
    c.execute("SELECT*FROM tasks WHERE user_id=?",(session["user_id"],)) 
    tasks=c.fetchall()
    conn.close()
    return render_template("dashboard.html",tasks=tasks)
@app.route("/delete/<int:id>")
def delete(id):
    conn=sqlite3.connect("todo.db")
    c=conn.cursor()
    c.execute("DELETE FROM tasks WHERE ID=?",(id,))
    conn.commit()
    conn.close()
    return redirect("/dashboard")
@app.route("/edit/<int:id>",methods=["GET","POST"])
def edit(id):
    conn=sqlite3.connect("todo.db")
    c=conn.cursor()
    if request.method=="POST":
        task=request.form.get("task")
        deadline=request.form.get("deadline")
        c.execute("UPDATE tasks SET task=?,deadline=? WHERE id=?",(task,deadline,id))
        conn.commit()
        conn.close()
        return redirect("/dashboard")
    c.execute("SELECT*FROM tasks WHERE id=?",(id,))
    task=c.fetchone()
    conn.close()
    return render_template("edit.html",task=task)
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
if __name__=="__main__":
    app.run(debug=True)
    