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
const partsSection = document.getElementById("partsSection");
const partsForm = document.getElementById("partsForm");
const partsMessage = document.getElementById("partsMessage");

let partsWoId = "";

const completeSection = document.getElementById("completeSection");
const completeForm = document.getElementById("completeForm");
const completeMessage = document.getElementById("completeMessage");

let completeWoId = "";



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

            } else if (order.status === "in_progress") {

                button.textContent = "Parts";

                button.onclick = function () {
                    selectPartsOrder(order);
                };

            } else if (order.status === "closed") {

                button.textContent = "Closed";
                button.disabled = true;

            } else {

                button.textContent = "-";
                button.disabled = true;

            }

            actionCell.appendChild(button);
            if (order.status === "in_progress") {

                const completeButton = document.createElement("button");

                completeButton.textContent = "Complete";

                completeButton.className =
                    "btn btn-outline-secondary btn-sm ms-1";

                completeButton.onclick = function () {
                    selectCompleteOrder(order);
                };

                actionCell.appendChild(completeButton);
            }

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



function selectOrder(order) {

    cancelStart();
    cancelParts();
    cancelComplete();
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

function selectStartOrder(order) {

    cancelAssign();
    cancelParts();
    cancelComplete();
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

function selectPartsOrder(order) {

    cancelAssign();
    cancelStart();
    cancelComplete();
    partsWoId = order.wo_id;

    showSelectedOrder(order);

    document.getElementById("partsOrder").textContent =
        "Work order: " + order.wo_id;

    emptySection.classList.add("d-none");
    partsSection.classList.remove("d-none");

    partsForm.reset();

    document.getElementById("totalCost").textContent =
        "Total cost: 0.00";

    partsMessage.textContent = "";
    assignMessage.textContent = "";
    startMessage.textContent = "";
}

function cancelParts() {

    partsSection.classList.add("d-none");
    emptySection.classList.remove("d-none");

    partsForm.reset();
    partsWoId = "";
    partsMessage.textContent = "";
}

function calculateTotal() {

    const qty = Number(document.getElementById("qty").value);

    const cost = Number(document.getElementById("unitCost").value);

    const total = qty * cost;

    document.getElementById("totalCost").textContent =
        "Total cost: " + total.toFixed(2);
}

document.getElementById("qty").addEventListener(
    "input", calculateTotal
);

document.getElementById("unitCost").addEventListener(
    "input", calculateTotal
);

partsForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const data = {
        part_no: document.getElementById("partNo").value.trim(),
        qty: Number(document.getElementById("qty").value),
        unit_cost: Number(document.getElementById("unitCost").value)
    };

    const button = partsForm.querySelector("button[type='submit']");

    button.disabled = true;

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/v1/work-orders/" +
            partsWoId + "/parts",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(data)
            }
        );

        const result = await response.json();

        if (response.status === 201) {

            cancelParts();
            clearSelectedOrder();

            partsMessage.className = "alert alert-success mt-3";

            partsMessage.textContent =
                "Part recorded successfully. Part Issue ID: " +
                result.part_issue_id;

            loadWorkOrders();

        } else {

            partsMessage.className = "alert alert-danger mt-3";

            partsMessage.textContent =
                result.error || "Unable to record parts.";

        }

    } catch (error) {

        partsMessage.className = "alert alert-danger mt-3";

        partsMessage.textContent = "Unable to connect to server.";

    } finally {

        button.disabled = false;

    }
});

function selectCompleteOrder(order) {

        cancelAssign();
        cancelStart();
        cancelParts();

        completeWoId = order.wo_id;

        showSelectedOrder(order);

        document.getElementById("completeOrder").textContent =
            "Work order: " + order.wo_id;

        emptySection.classList.add("d-none");
        completeSection.classList.remove("d-none");

        completeForm.reset();

        completeMessage.textContent = "";
        assignMessage.textContent = "";
        startMessage.textContent = "";
        partsMessage.textContent = "";
    }

    function cancelComplete() {

        completeSection.classList.add("d-none");
        emptySection.classList.remove("d-none");

        completeForm.reset();
        completeWoId = "";
        completeMessage.textContent = "";
    }

    completeForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const actionTaken =
            document.getElementById("actionTaken").value.trim();

        if (actionTaken === "") {

            completeMessage.className = "alert alert-danger mt-3";

            completeMessage.textContent =
                "Action taken is required.";

            return;
        }

        const button =
            completeForm.querySelector("button[type='submit']");

        button.disabled = true;

        try {

            const response = await fetch(
                "http://127.0.0.1:5000/api/v1/work-orders/" +
                completeWoId + "/complete",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        action_taken: actionTaken
                    })
                }
            );

            const result = await response.json();

            if (response.ok && result.status === "completed") {

                cancelComplete();
                clearSelectedOrder();

                completeMessage.className = "alert alert-success mt-3";

                completeMessage.textContent =
                    "Work order completed successfully.";

                loadWorkOrders();

            } else {

                completeMessage.className = "alert alert-danger mt-3";

                completeMessage.textContent =
                    result.error || "Unable to complete work order.";

            }

        } catch (error) {

            completeMessage.className = "alert alert-danger mt-3";

            completeMessage.textContent =
                "Unable to connect to server.";

        } finally {

            button.disabled = false;

        }
    });



loadWorkOrders();