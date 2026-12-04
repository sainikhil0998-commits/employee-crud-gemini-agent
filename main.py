import os
from fastapi import FastAPI
from pydantic import BaseModel
import pymysql

app = FastAPI()


# MySQL Database Connection
def get_connection():
    connection = pymysql.connect(
        host="localhost",
        user="root",
        password=os.environ["MYSQL_PASSWORD"],
        database="employee_db"
    )

    return connection




# model Creation
class Employee(BaseModel):
    employee_id: int
    name: str
    salary: float
    department: str


#Created Api to add employee details 
@app.post("/employees")
def add_employee(employee: Employee):

    connection = get_connection()

    cursor = connection.cursor()

    query = """
        INSERT INTO employee
        (employee_id, name, salary, department)
        VALUES (%s, %s, %s, %s)
    """

    values = (
        employee.employee_id,
        employee.name,
        employee.salary,
        employee.department
    )

    cursor.execute(query, values)

    connection.commit()

    cursor.close()
    connection.close()

    return {"message": "Employee added successfully"}


#Created Api to read employee details by employee id 
@app.get("/employees/{employee_id}")
def get_employee_by_id(employee_id: int):

    connection = get_connection()

    cursor = connection.cursor(pymysql.cursors.DictCursor)

    query = "SELECT * FROM employee WHERE employee_id = %s"

    cursor.execute(query, (employee_id,))

    employee = cursor.fetchone()

    cursor.close()
    connection.close()

    if employee is None:
        return {"message": "Employee not found"}

    return employee

#Created Api to update employee details 
@app.put("/employees/{employee_id}")
def update_employee(employee_id: int, employee: Employee):

    connection = get_connection()

    cursor = connection.cursor()

    query = """
        UPDATE employee
        SET name = %s,
            salary = %s,
            department = %s
        WHERE employee_id = %s
    """

    values = (
        employee.name,
        employee.salary,
        employee.department,
        employee_id
    )

    cursor.execute(query, values)

    connection.commit()

    updated_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows > 0:
        return {"message": "Employee updated successfully"}
    else:
        return {"message": "Employee not found"}


#Created Api to delete employee details by employee id 
@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: int):

    connection = get_connection()

    cursor = connection.cursor()

    query = "DELETE FROM employee WHERE employee_id = %s"

    cursor.execute(query, (employee_id,))

    connection.commit()

    deleted_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if deleted_rows > 0:
        return {"message": "Employee deleted successfully"}
    else:
        return {"message": "Employee not found"}


#Created Api to list all employee details
@app.get("/employees")
def get_all_employees():

    connection = get_connection()

    cursor = connection.cursor(pymysql.cursors.DictCursor)

    query = "SELECT * FROM employee"

    cursor.execute(query)

    employees = cursor.fetchall()

    cursor.close()
    connection.close()

    return employees
