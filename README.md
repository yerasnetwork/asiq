# Midka DBMS

A simple command-line CRUD application built with **Python** and **PostgreSQL**.  
The application connects to a PostgreSQL database and performs Create, Read, Update, and Delete operations on the `employees` table.  
Additionally, it includes a complex SELECT query and protection against SQL injection.

---

## 📌 Prerequisites

- **Operating System:** Windows  
- **Programming Language:** Python  
- **Database:** PostgreSQL  
- **Installed Tools:**  
  - [PostgreSQL](https://www.postgresql.org/download/)  
  - [Python 3](https://www.python.org/downloads/)

### 🧰 Python Dependencies

Before running the app, install the required libraries:

```bash
pip install python-dotenv
pip install psycopg2
pip install psycopg2-binary
⚙️ Environment Variables
The application uses environment variables for database connection.
Create a .env file in the project root and add the following:

env
Копировать код
PGHOST=localhost
PGPORT=5432
PGDATABASE=labdb
PGUSER=postgres
PGPASSWORD=kali
⚠️ Make sure your PostgreSQL server is running and the credentials are correct.

🗃️ Database Structure
Database: labdb
Table: employees

Column	Type	Description
id	SERIAL PRIMARY KEY	Unique employee ID
name	TEXT	Employee name
age	INT	Employee age
city	TEXT	Employee city

🚀 Running the Application
To start the app:

bash
Копировать код
python main.py
The program provides a simple command-line interface to:

Create new employee records

Read all employees or by ID

Update employee data by ID

Delete employee records by ID

Run a complex SELECT query with multiple conditions

🔐 SQL Injection Protection
All database queries are executed using parameterized SQL statements to prevent SQL injection attacks.
The application safely handles malicious input and rejects injection attempts.

📝 Features Overview
✅ Database connection using environment variables

✅ Full CRUD functionality (Create, Read, Update, Delete)

✅ Complex SELECT with AND / OR predicates

✅ SQL injection protection

✅ Easy to set up and run

📄 License
This project was created for an academic lab assignment.
You may use and modify it for educational purposes.
