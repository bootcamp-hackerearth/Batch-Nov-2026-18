const table = document.getElementById("workOrderTable");
const message = document.getElementById("message");

const emptySection = document.getElementById("emptySection");

const assignSection = document.getElementById("assignSection");
const assignForm = document.getElementById("assignForm");
const assignMessage = document.getElementById("assignMessage");

const startSection = document.getElementById("startSection");
const startForm = document.getElementById("startForm");
const startMessage = document.getElementById("startMessage");

let selectedWoId = "";
let startWoId = "";

// User Story 3 - Load Work Orders

async function loadWorkOrders() {

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/v1/work-orders"
        );

        if (!response.ok) {
            throw new Error("Failed to load work orders");
        }

        const orders = await response.json();

        table.innerHTML = "";

        for (const order of orders) {

            const row = table.insertRow();

            const idCell = row.insertCell();

            idCell.textContent =
                order.wo_id.slice(0, 4) + "..." +
                order.wo_id.slice(-4);

            idCell.title = order.wo_id;

            row.insertCell().textContent = order.asset_id;

            const statusCell = row.insertCell();
            const badge = document.createElement("span");

            badge.textContent = order.status.replaceAll("_", " ");
            badge.className = "badge text-bg-secondary";

            if (order.status === "new") {
                badge.className = "badge text-bg-primary";
            } else if (order.status === "assigned") {
                badge.className = "badge text-bg-warning";
            } else if (order.status === "in_progress") {
                badge.className = "badge text-bg-info";
            } else if (order.status === "completed") {
                badge.className = "badge text-bg-success";
            }

            statusCell.appendChild(badge);

            const actionCell = row.insertCell();
            const button = document.createElement("button");

            button.className = "btn btn-outline-secondary btn-sm";

            if (order.status === "new") {

                button.textContent = "Assign";

                button.onclick = function () {
                    selectOrder(order);
                };

            } else if (order.status === "assigned") {

                button.textContent = "Start";

                button.onclick = function () {
                    selectStartOrder(order);
                };

            } else if (order.status === "closed") {

                button.textContent = "Closed";
                button.disabled = true;

            } else {

                button.textContent = "-";
                button.disabled = true;

            }

            actionCell.appendChild(button);

            row.onclick = function () {
                showSelectedOrder(order);
            };
        }

        message.className = "text-muted";

        if (orders.length === 0) {
            message.textContent = "No work orders found.";
        } else {
            message.textContent =
                "Showing " + orders.length + " work orders";
        }

    } catch (error) {

        message.className = "text-danger";
        message.textContent = "Unable to load work orders.";

    }
}

// Display selected work order

function showSelectedOrder(order) {

    document.getElementById("selectedDetails").textContent =
        order.wo_id + " | " + order.asset_id;

    document.getElementById("selectedSkill").textContent =
        "Skill: " + order.skill_required +
        " | Technician: " + (order.technician_id || "Unassigned");

    document.getElementById("selectedRequest").textContent =
        "Request ID: " + order.request_id;

    document.getElementById("selectedDue").textContent =
        "Due By (UTC): " + (order.due_by || "-");
}

// User Story 4 - Assign Technician

function selectOrder(order) {

    cancelStart();

    selectedWoId = order.wo_id;

    showSelectedOrder(order);

    document.getElementById("selectedOrder").textContent =
        "Work order: " + order.wo_id;

    emptySection.classList.add("d-none");
    assignSection.classList.remove("d-none");

    assignForm.reset();
    assignMessage.textContent = "";
    startMessage.textContent = "";
}

function cancelAssign() {

    assignSection.classList.add("d-none");
    emptySection.classList.remove("d-none");

    assignForm.reset();
    selectedWoId = "";
}

assignForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const shift = document.getElementById("currentShift").value;
    const button = assignForm.querySelector("button[type='submit']");

    button.disabled = true;

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/v1/work-orders/" +
            selectedWoId + "/assign",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    current_shift: shift
                })
            }
        );

        const result = await response.json();

        if (response.ok) {

            assignMessage.className = "alert alert-success mt-3";

            assignMessage.textContent =
                "Technician assigned successfully: " +
                result.technician_id;

            cancelAssign();
            clearSelectedOrder();
            loadWorkOrders();

        } else {

            assignMessage.className = "alert alert-danger mt-3";

            assignMessage.textContent =
                result.error || "Unable to assign technician.";

        }

    } catch (error) {

        assignMessage.className = "alert alert-danger mt-3";
        assignMessage.textContent = "Unable to connect to server.";

    } finally {

        button.disabled = false;

    }
});

// User Story 5 - Start Work

function selectStartOrder(order) {

    cancelAssign();

    startWoId = order.wo_id;

    showSelectedOrder(order);

    document.getElementById("startOrder").textContent =
        "Work order: " + order.wo_id;

    emptySection.classList.add("d-none");
    startSection.classList.remove("d-none");

    startForm.reset();
    startMessage.textContent = "";
    assignMessage.textContent = "";
}

function cancelStart() {

    startSection.classList.add("d-none");
    emptySection.classList.remove("d-none");

    startForm.reset();
    startWoId = "";
}

startForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const data = {
        lock_out_confirmed:
            document.getElementById("lockOutConfirmed").checked,

        lock_number:
            document.getElementById("lockNumber").value.trim()
    };

    const button = startForm.querySelector("button[type='submit']");

    button.disabled = true;

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/v1/work-orders/" +
            startWoId + "/start",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(data)
            }
        );

        const result = await response.json();

        if (response.ok && result.status === "in_progress") {

            startMessage.className = "alert alert-success mt-3";
            startMessage.textContent = "Work started successfully.";

            cancelStart();
            clearSelectedOrder();
            loadWorkOrders();

        } else {

            startMessage.className = "alert alert-danger mt-3";

            startMessage.textContent =
                result.error || "Unable to start work.";

        }

    } catch (error) {

        startMessage.className = "alert alert-danger mt-3";
        startMessage.textContent = "Unable to connect to server.";

    } finally {

        button.disabled = false;

    }
});

function clearSelectedOrder() {

    document.getElementById("selectedDetails").textContent =
        "No work order selected";

    document.getElementById("selectedSkill").textContent = "";
    document.getElementById("selectedRequest").textContent = "";
    document.getElementById("selectedDue").textContent = "";
}

loadWorkOrders();