
from google import genai
from google.genai import types
from pydantic import BaseModel
import os
import json

from main import (
    app,
    Employee,
    add_employee,
    get_employee_by_id,
    update_employee,
    delete_employee,
    get_all_employees
)


# Create Gemini client
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# User input model
class UserInput(BaseModel):
    prompt: str


# 1. Add Employee Tool
def add_employee_tool(
    employee_id: int,
    name: str,
    salary: float,
    department: str
) -> dict:
    """Add a new employee to the database."""

    employee = Employee(
        employee_id=employee_id,
        name=name,
        salary=salary,
        department=department
    )

    return add_employee(employee)


# 2. Get Employee Tool
def get_employee_tool(employee_id: int) -> dict:
    """Get employee details by employee ID."""

    return get_employee_by_id(employee_id)


# 3. Update Employee Tool
def update_employee_tool(
    employee_id: int,
    name: str,
    salary: float,
    department: str
) -> dict:
    """Update existing employee details by employee ID."""

    employee = Employee(
        employee_id=employee_id,
        name=name,
        salary=salary,
        department=department
    )

    return update_employee(employee_id, employee)


# 4. Delete Employee Tool
def delete_employee_tool(employee_id: int) -> dict:
    """Delete an employee by employee ID."""

    return delete_employee(employee_id)


# 5. List All Employees Tool
def list_employees_tool() -> dict:
    """Get all employee details from the database."""

    employees = get_all_employees()

    employees = json.loads(
        json.dumps(employees, default=float)
    )

    return {"employees": employees}


# List of available tools
tools = [
    add_employee_tool,
    get_employee_tool,
    update_employee_tool,
    delete_employee_tool,
    list_employees_tool
]


# Create Gemini Agent API
@app.post("/agent")
def run_agent(user: UserInput):

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user.prompt,
        config=types.GenerateContentConfig(
            tools=tools,
            system_instruction=(
                "You are an employee management agent. "
                "Select the appropriate CRUD tool based "
                "on the user's prompt. "
                "If required details are missing, "
                "ask the user. "
                "Do not invent employee information. "
                "Only update or delete employees when "
                "the user explicitly requests it. "
                "Report the actual result returned "
                "by the tool."
            )
        )
    )

    return {
        "message": response.text
    }

