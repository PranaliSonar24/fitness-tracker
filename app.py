from flask import Flask, render_template, request, redirect, session
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

import mysql.connector
import pandas as pd
from datetime import datetime

import matplotlib.pyplot as plt

import io
import base64

app = Flask(__name__)
app.secret_key = "secret123"

# -------------------------
# DB CONNECTION
# -------------------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="cdac",
    database="fitness_db"
)
cursor = conn.cursor()







def get_user_goal(username):
    df = pd.read_sql(
        "SELECT steps FROM fitness_data WHERE username=%s ORDER BY date DESC LIMIT 7",
        conn,
        params=(username,)
    )

    if df.empty:
        return 8000  # default

    avg = df["steps"].mean()
    return int(avg * 1.1)






# -------------------------
# LOGIN
# -------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cursor.fetchone()

        if user:
            session["user"] = username
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid Login")

    return render_template("login.html")


# -------------------------
# REGISTER
# -------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, password)
        )
        conn.commit()

        return redirect("/")

    return render_template("register.html")


# -------------------------
# DASHBOARD
# -------------------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    today = datetime.now().strftime("%Y-%m-%d")

    cursor.execute(
        "SELECT * FROM fitness_data WHERE username=%s AND date=%s",
        (session["user"], today)
    )
    today_data = cursor.fetchone()
    goal = get_user_goal(session["user"])

    return render_template(
    "dashboard.html",
    today_data=today_data,
    goal=goal
)


# -------------------------
# ADD / DAILY TRACKING
# -------------------------
@app.route("/add", methods=["GET", "POST"])
def add():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        name = session["user"]
        username = session["user"]

        steps = int(request.form["steps"])
        calories = steps * 0.04
        hr = int(request.form["hr"])
        sleep = float(request.form["sleep"])

        date = datetime.now().strftime("%Y-%m-%d")

        # Check if already exists
        cursor.execute(
            "SELECT * FROM fitness_data WHERE username=%s AND date=%s",
            (username, date)
        )
        existing = cursor.fetchone()

        if existing:
            return redirect(f"/update/{existing[0]}")

        cursor.execute("""
        INSERT INTO fitness_data
        (name, date, steps, calories, heart_rate, sleep, username)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (name, date, steps, calories, hr, sleep, username))

        conn.commit()

        
        goal = get_user_goal(username)
        msg = "Goal Achieved!" if steps >= goal else "Goal Not Met"
        # return render_template("result.html", message=msg)

        #  Smart Suggestions
        suggestions = []

        if steps < 8000:
            suggestions.append("Increase your daily steps 🚶")
        elif steps > 12000:
            suggestions.append("Great job! Keep it up 💪")

        if sleep < 7:
            suggestions.append("Get at least 7 hours of sleep 😴")

        if hr > 100:
            suggestions.append("High heart rate detected ❤️‍🔥, take rest")

        return render_template(
            "result.html",
            message=msg,
            suggestions=suggestions
        )

    return render_template("add.html")



# -------------------------
# UPDATE
# -------------------------
@app.route("/update/<int:id>", methods=["GET", "POST"])
def update(id):
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        name = session["user"]
        steps = int(request.form["steps"])
        calories = int(request.form["calories"])
        heart_rate = int(request.form["heart_rate"])
        sleep = float(request.form["sleep"])

        cursor.execute("""
        UPDATE fitness_data
        SET name=%s, steps=%s, calories=%s, heart_rate=%s, sleep=%s
        WHERE id=%s AND username=%s
        """, (name, steps, calories, heart_rate, sleep, id, session["user"]))

        conn.commit()
        return redirect("/view")

    cursor.execute(
        "SELECT * FROM fitness_data WHERE id=%s AND username=%s",
        (id, session["user"])
    )
    data = cursor.fetchone()

    return render_template("update.html", data=data)


# -------------------------
# VIEW
# -------------------------
@app.route("/view")
def view():
    if "user" not in session:
        return redirect("/")

    username = session["user"]

    if username == "admin":
        cursor.execute("SELECT DISTINCT username FROM fitness_data")
        data = cursor.fetchall()
        return render_template("users.html", data=data)
    else:
        cursor.execute(
            "SELECT * FROM fitness_data WHERE username=%s",
            (username,)
        )
        data = cursor.fetchall()
        return render_template("view.html", data=data)


# -------------------------
# USER HISTORY
# -------------------------
@app.route("/user/<username>")
def user_history(username):
    cursor.execute(
        "SELECT * FROM fitness_data WHERE username=%s",
        (username,)
    )
    data = cursor.fetchall()

    return render_template("user_history.html", data=data, user=username)


# -------------------------
# ANALYSIS
# -------------------------
@app.route("/analysis/<username>")
def analysis(username):
    if "user" not in session:
        return redirect("/")

    df = pd.read_sql(
        "SELECT * FROM fitness_data WHERE username=%s",
        conn,
        params=(username,)
    )

    if df.empty:
        return "No data available"

    avg_steps = df["steps"].mean()
    max_steps = df["steps"].max()

    return render_template(
        "analysis.html",
        avg_steps=avg_steps,
        max_steps=max_steps,
        user=username
    )


# -------------------------
# CHART
# -------------------------
@app.route("/chart/<username>")
def chart(username):
    if "user" not in session:
        return redirect("/")

    df = pd.read_sql(
        "SELECT * FROM fitness_data WHERE username=%s",
        conn,
        params=(username,)
    )

    if df.empty:
        return "No data available"

    return render_template(
        "chart.html",
        dates=list(df["date"].astype(str)),
        steps=list(df["steps"]),
        calories=list(df["calories"]),
        sleep=list(df["sleep"])
    )


# -------------------------
# COMPARE (ADMIN ONLY)
# -------------------------
@app.route("/compare")
def compare():
    if "user" not in session or session["user"] != "admin":
        return redirect("/")

    df = pd.read_sql("SELECT * FROM fitness_data", conn)

    avg_steps = df.groupby("username")["steps"].mean()

    return render_template(
        "compare.html",
        users=list(avg_steps.index),
        steps=list(avg_steps.values)
    )


# -------------------------
# DELETE
# -------------------------
@app.route("/delete/<int:id>")
def delete(id):
    if "user" not in session:
        return redirect("/")

    username = session["user"]

    if username == "admin":
        cursor.execute("DELETE FROM fitness_data WHERE id=%s", (id,))
    else:
        cursor.execute(
            "DELETE FROM fitness_data WHERE id=%s AND username=%s",
            (id, username)
        )

    conn.commit()
    return redirect("/view")


# -------------------------
# REPORT
# -------------------------
@app.route("/report")
def report():
    username = session["user"]

    # Fetch data
    if username == "admin":
        df = pd.read_sql("SELECT * FROM fitness_data", conn)
    else:
        df = pd.read_sql(
            "SELECT * FROM fitness_data WHERE username=%s",
            conn,
            params=(username,)
        )

    # PDF Setup
    doc = SimpleDocTemplate("report.pdf")
    styles = getSampleStyleSheet()
    content = []

    # HEADER
    content.append(Paragraph("🏋️ Fitness Report", styles["Title"]))
    content.append(Paragraph(f"User: {username}", styles["Heading2"]))
    content.append(Paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d')}", styles["Normal"]))

    content.append(Paragraph(" ", styles["Normal"]))

    # SUMMARY
    avg_steps = df["steps"].mean()
    avg_cal = df["calories"].mean()
    avg_sleep = df["sleep"].mean()

    content.append(Paragraph("📊 Summary", styles["Heading2"]))
    content.append(Paragraph(f"Total Days: {len(df)}", styles["Normal"]))
    content.append(Paragraph(f"Average Steps: {int(avg_steps)}", styles["Normal"]))
    content.append(Paragraph(f"Average Calories: {int(avg_cal)}", styles["Normal"]))
    content.append(Paragraph(f"Average Sleep: {round(avg_sleep,1)} hrs", styles["Normal"]))

    content.append(Paragraph(" ", styles["Normal"]))

    #  PERFORMANCE RATING
    content.append(Paragraph("🏆 Performance Rating", styles["Heading2"]))

    if avg_steps >= 10000:
        rating = "Excellent 💪"
    elif avg_steps >= 8000:
        rating = "Good 👍"
    else:
        rating = "Needs Improvement ⚠️"

    content.append(Paragraph(f"Overall Performance: {rating}", styles["Normal"]))

    content.append(Paragraph(" ", styles["Normal"]))

    # SUGGESTIONS
    content.append(Paragraph("💡 Suggestions", styles["Heading2"]))

    if avg_steps < 8000:
        content.append(Paragraph("- Increase your daily steps", styles["Normal"]))
    else:
        content.append(Paragraph("- Maintain your activity level", styles["Normal"]))

    if avg_sleep < 7:
        content.append(Paragraph("- Improve sleep duration", styles["Normal"]))

    content.append(Paragraph(" ", styles["Normal"]))

    #  GRAPH 
    plt.figure()
    plt.plot(df["date"], df["steps"])
    plt.title("Steps Over Time")
    plt.xticks(rotation=45)

    img_path = "chart.png"
    plt.savefig(img_path)
    plt.close()

    from reportlab.platypus import Image
    content.append(Paragraph("📈 Steps Graph", styles["Heading2"]))
    content.append(Image(img_path, width=400, height=200))

    content.append(Paragraph(" ", styles["Normal"]))

    #  DAILY RECORDS
    content.append(Paragraph("📅 Daily Records", styles["Heading2"]))

    for _, row in df.iterrows():
        text = f"{row['date']} | Steps: {row['steps']} | Calories: {row['calories']} | Sleep: {row['sleep']}"
        content.append(Paragraph(text, styles["Normal"]))

    # BUILD PDF
    doc.build(content)

    return "PDF Generated Successfully!"


# -------------------------
# SUGGESTION
# -------------------------
@app.route("/suggestion")
def suggestion():
    df = pd.read_sql("SELECT * FROM fitness_data", conn)

    avg_steps = df["steps"].mean()
    avg_sleep = df["sleep"].mean()

    step_msg = "Increase daily steps." if avg_steps < 8000 else "Good step count!"
    sleep_msg = "Sleep more." if avg_sleep < 7 else "Good sleep!"

    return render_template("suggestion.html", step_msg=step_msg, sleep_msg=sleep_msg)



@app.route("/info")
def info():
    return render_template("info.html")




# -------------------------
# LOGOUT
# -------------------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


# -------------------------
# RUN
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)