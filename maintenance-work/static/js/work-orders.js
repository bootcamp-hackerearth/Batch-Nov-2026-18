const table = document.getElementById("workOrderTable");
const message = document.getElementById("message");

const assignSection = document.getElementById("assignSection");
const assignForm = document.getElementById("assignForm");
const assignMessage = document.getElementById("assignMessage");

let selectedWoId = "";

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

            row.insertCell().textContent = order.wo_id;
            row.insertCell().textContent = order.request_id;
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

            row.insertCell().textContent = order.skill_required;
            row.insertCell().textContent = order.technician_id || "-";
            row.insertCell().textContent = order.due_by || "-";
            const actionCell = row.insertCell();
            if (order.status === "new") {
                const button = document.createElement("button");

                button.textContent = "Assign";
                button.className = "btn btn-primary btn-sm";
                button.onclick = function () {
                    selectOrder(order);
                };
                actionCell.appendChild(button);
            } else {

                actionCell.textContent = "-";

            }
        }

        message.className = "text-muted mb-0";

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

function selectOrder(order) {
    selectedWoId = order.wo_id;
    document.getElementById("selectedOrder").textContent =
        "Work Order: " + order.wo_id +
        " | Asset: " + order.asset_id +
        " | Skill: " + order.skill_required;

    assignSection.classList.remove("d-none");

    assignForm.reset();
    assignMessage.textContent = "";

    assignSection.scrollIntoView();
}

function cancelAssign() {
    assignSection.classList.add("d-none");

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

loadWorkOrders();