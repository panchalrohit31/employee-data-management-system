
import sqlite3
import csv
from pathlib import Path

DB_NAME = "employees.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def setup_database():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                department TEXT NOT NULL,
                salary REAL NOT NULL
            )
        """)
    print("Database ready!")


def add_employee():
    try:
        name = input("Employee name: ").strip()
        email = input("Email: ").strip()
        department = input("Department: ").strip()
        salary = float(input("Salary: "))

        if not all([name, email, department]) or salary <= 0:
            print("Invalid employee details.")
            return

        with connect_db() as conn:
            conn.execute("""
                INSERT INTO employees (name, email, department, salary)
                VALUES (?, ?, ?, ?)
            """, (name, email, department, salary))

        print("Employee added successfully!")

    except ValueError:
        print("Salary must be a valid number.")
    except sqlite3.IntegrityError:
        print("This email already exists.")


def view_employees():
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT * FROM employees ORDER BY id"
        ).fetchall()

    if not rows:
        print("No employee records found.")
        return

    print("\nID | Name | Email | Department | Salary")
    print("-" * 75)

    for row in rows:
        print(row)


def search_employee():
    keyword = input("Enter employee name or email: ").strip()

    with connect_db() as conn:
        rows = conn.execute("""
            SELECT * FROM employees
            WHERE name LIKE ? OR email LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%")).fetchall()

    for row in rows:
        print(row)

    if not rows:
        print("No matching employee found.")


def update_employee():
    try:
        employee_id = int(input("Enter employee ID: "))
        salary = float(input("Enter new salary: "))

        if salary <= 0:
            print("Salary must be greater than zero.")
            return

        with connect_db() as conn:
            cursor = conn.execute("""
                UPDATE employees SET salary = ?
                WHERE id = ?
            """, (salary, employee_id))

        if cursor.rowcount:
            print("Employee salary updated.")
        else:
            print("Employee not found.")

    except ValueError:
        print("Enter valid numeric values.")


def delete_employee():
    try:
        employee_id = int(input("Enter employee ID: "))

        with connect_db() as conn:
            cursor = conn.execute(
                "DELETE FROM employees WHERE id = ?",
                (employee_id,)
            )

        if cursor.rowcount:
            print("Employee deleted successfully.")
        else:
            print("Employee not found.")

    except ValueError:
        print("Enter a valid employee ID.")


def filter_department():
    department = input("Enter department: ").strip()

    with connect_db() as conn:
        rows = conn.execute("""
            SELECT * FROM employees
            WHERE department LIKE ?
        """, (f"%{department}%",)).fetchall()

    for row in rows:
        print(row)

    if not rows:
        print("No employees found in this department.")


def salary_analytics():
    with connect_db() as conn:
        summary = conn.execute("""
            SELECT COUNT(*), AVG(salary),
                   MIN(salary), MAX(salary)
            FROM employees
        """).fetchone()

        departments = conn.execute("""
            SELECT department, COUNT(*), AVG(salary)
            FROM employees
            GROUP BY department
        """).fetchall()

    print("\n--- Salary Analytics ---")
    print("Total employees:", summary[0])
    print("Average salary:", round(summary[1] or 0, 2))
    print("Minimum salary:", summary[2] or 0)
    print("Maximum salary:", summary[3] or 0)

    print("\n--- Department Report ---")
    for department, count, average in departments:
        print(department, "| Employees:", count,
              "| Average salary:", round(average, 2))


def export_csv():
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT * FROM employees"
        ).fetchall()

    if not rows:
        print("No data available to export.")
        return

    with open("employee_report.csv", "w",
              newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["ID", "Name", "Email", "Department", "Salary"]
        )
        writer.writerows(rows)

    print("CSV report exported successfully!")


def main():
    setup_database()

    while True:
        print("\n===== EMPLOYEE DATA MANAGEMENT SYSTEM =====")
        print("1. Add Employee")
        print("2. View Employees")
        print("3. Search Employee")
        print("4. Update Employee Salary")
        print("5. Delete Employee")
        print("6. Filter by Department")
        print("7. Salary Analytics")
        print("8. Export CSV Report")
        print("9. Exit")

        choice = input("\nEnter your choice: ").strip()

        actions = {
            "1": add_employee,
            "2": view_employees,
            "3": search_employee,
            "4": update_employee,
            "5": delete_employee,
            "6": filter_department,
            "7": salary_analytics,
            "8": export_csv
        }

        if choice == "9":
            print("Application closed.")
            break

        action = actions.get(choice)

        if action:
            action()
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
