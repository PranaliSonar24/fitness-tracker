# 🏋️ Fitness Tracker Web Application

## 📌 Overview

This is a Flask-based web application that helps users track their daily fitness activities such as steps, calories, heart rate, and sleep. It provides personalized insights, dynamic goals, and data visualization.

---

## 🚀 Features

### 👤 User Features

* User Registration & Login
* Add Daily Fitness Data
* Automatic Calorie Calculation
* Personalized Suggestions
* Dynamic Daily Goals (based on history)
* View Data History
* Charts & Analysis
* Fitness Information Blog

### 👑 Admin Features

* View All Users
* View Individual User History
* Compare Users (analytics)
* Delete Records

---

## 🛠️ Tech Stack

* **Frontend:** HTML, CSS, Bootstrap
* **Backend:** Flask (Python)
* **Database:** MySQL
* **Data Analysis:** Pandas
* **Visualization:** Chart.js
* **PDF Generation:** ReportLab

---

## 📂 Project Structure

```
Fitness Tracker/
│
├── app.py
├── templates/
├── static/
├── requirements.txt
├── README.md
```

---

## ⚙️ Installation

1. Clone the repository:

```
git clone <your-repo-link>
```

2. Install dependencies:

```
pip install -r requirements.txt
```

3. Setup MySQL database:

* Create database: `fitness_db`
* Run schema.sql (if available)

4. Run the application:

```
python app.py
```

5. Open browser:

```
http://127.0.0.1:5000/
```

---

## 📊 Key Functionalities

* Role-based access (Admin/User)
* Dynamic goal calculation using past data
* Data visualization using charts
* Personalized suggestions based on activity

---

## 📄 Report Generation

The system generates a PDF report of user fitness data using ReportLab.

---

## 🎯 Future Enhancements

* AI-based fitness recommendations
* Weekly/monthly reports
* Mobile app integration

---

## 👨‍💻 Author

Pranali Sonar