const modal = document.getElementById("employeeModal");
const form = document.getElementById("employeeForm");

let editingId = null;
let searchTimer;
let requestSequence = 0;

const fields = [
    "employee_id",
    "name",
    "email",
    "department",
    "designation",
    "salary",
    "joining_date",
    "status"
];


async function api(url, options = {}) {

    const response = await fetch(url, options);

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed");
    }

    return data;
}


function showMessage(message) {
    document.getElementById("message").textContent = message;
}


async function loadDashboard() {

    const data = await api("/api/dashboard");

    document.getElementById("totalEmployees")
        .textContent = data.total_employees;

    document.getElementById("activeEmployees")
        .textContent = data.active_employees;

    document.getElementById("totalDepartments")
        .textContent = data.total_departments;

    document.getElementById("onLeave")
        .textContent = data.on_leave;
}


async function loadDepartments() {

    const departments = await api("/api/departments");

    const select = document.getElementById(
        "departmentFilter"
    );

    const previousValue = select.value;

    select.replaceChildren(
        new Option("All Departments", "")
    );

    departments.forEach(department => {
        select.add(new Option(department, department));
    });

    select.value = departments.includes(previousValue)
        ? previousValue
        : "";
}


async function loadEmployees() {

    const currentRequest = ++requestSequence;

    const params = new URLSearchParams({
        search: document.getElementById("search").value,
        department: document.getElementById(
            "departmentFilter"
        ).value,
        status: document.getElementById(
            "statusFilter"
        ).value
    });

    try {

        const employees = await api(
            `/api/employees?${params}`
        );

        if (currentRequest !== requestSequence) return;

        const table = document.getElementById(
            "employeeTable"
        );

        table.replaceChildren();

        if (employees.length === 0) {

            const row = table.insertRow();
            const cell = row.insertCell();

            cell.colSpan = 9;
            cell.textContent = "No employees found";

            return;
        }

        employees.forEach(employee => {

            const row = table.insertRow();

            const salary = Number(employee.salary)
                .toLocaleString("en-IN", {
                    style: "currency",
                    currency: "INR"
                });

            const values = [
                employee.employee_id,
                employee.name,
                employee.email,
                employee.department,
                employee.designation,
                salary,
                employee.joining_date,
                employee.status
            ];

            values.forEach((value, index) => {

                const cell = row.insertCell();

                cell.textContent = value;

                if (index === 7) {
                    cell.className =
                        "status-" +
                        value.toLowerCase()
                            .replaceAll(" ", "-");
                }
            });

            const actions = row.insertCell();

            const editButton = document.createElement(
                "button"
            );

            editButton.textContent = "Edit";
            editButton.className = "edit-button";

            editButton.addEventListener("click", () => {
                openEdit(employee);
            });

            const deleteButton = document.createElement(
                "button"
            );

            deleteButton.textContent = "Delete";
            deleteButton.className = "delete-button";

            deleteButton.addEventListener("click", () => {
                deleteEmployee(employee.employee_id);
            });

            actions.append(editButton, deleteButton);

        });

    } catch (error) {
        showMessage(error.message);
    }
}


function openAdd() {

    editingId = null;

    form.reset();

    document.getElementById("employee_id").readOnly = false;

    document.getElementById("formTitle")
        .textContent = "Add Employee";

    document.getElementById("formError")
        .textContent = "";

    modal.showModal();
}


function openEdit(employee) {

    editingId = employee.employee_id;

    fields.forEach(field => {
        document.getElementById(field).value =
            employee[field];
    });

    document.getElementById("employee_id").readOnly = true;

    document.getElementById("formTitle")
        .textContent = "Edit Employee";

    document.getElementById("formError")
        .textContent = "";

    modal.showModal();
}


form.addEventListener("submit", async event => {

    event.preventDefault();

    const submitButton = form.querySelector(
        'button[type="submit"]'
    );

    submitButton.disabled = true;

    const employee = {};

    fields.forEach(field => {
        employee[field] = document.getElementById(
            field
        ).value;
    });

    employee.salary = Number(employee.salary);

    const url = editingId
        ? `/api/employees/${encodeURIComponent(editingId)}`
        : "/api/employees";

    try {

        const result = await api(url, {
            method: editingId ? "PUT" : "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(employee)
        });

        modal.close();

        showMessage(result.message);

        await refresh();

    } catch (error) {

        document.getElementById("formError")
            .textContent = error.message;

    } finally {
        submitButton.disabled = false;
    }

});


async function deleteEmployee(employeeId) {

    if (!confirm(`Delete employee ${employeeId}?`)) {
        return;
    }

    try {

        const result = await api(
            `/api/employees/${encodeURIComponent(employeeId)}`,
            { method: "DELETE" }
        );

        showMessage(result.message);

        await refresh();

    } catch (error) {
        showMessage(error.message);
    }
}


async function checkHealth() {

    const health = document.getElementById("health");

    try {

        await api("/health");

        health.textContent = "● System Online";
        health.style.color = "#86efac";

    } catch (error) {

        health.textContent = "● System Unavailable";
        health.style.color = "#fca5a5";
    }
}


async function refresh() {

    try {

        await loadDepartments();

        await Promise.all([
            loadEmployees(),
            loadDashboard(),
            checkHealth()
        ]);

    } catch (error) {
        showMessage(error.message);
        await checkHealth();
    }
}


document.getElementById("addButton")
    .addEventListener("click", openAdd);

document.getElementById("closeButton")
    .addEventListener("click", () => modal.close());

document.getElementById("search")
    .addEventListener("input", () => {

        clearTimeout(searchTimer);

        searchTimer = setTimeout(loadEmployees, 300);
    });

document.getElementById("departmentFilter")
    .addEventListener("change", loadEmployees);

document.getElementById("statusFilter")
    .addEventListener("change", loadEmployees);

refresh();

setInterval(checkHealth, 30000);
