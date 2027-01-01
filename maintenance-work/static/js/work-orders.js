const table = document.getElementById("workOrderTable");
const message = document.getElementById("message");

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
        }

        if (orders.length === 0) {
            message.textContent = "No work orders found.";
        } else {
            message.textContent = "Showing " + orders.length + " work orders";
        }

    } catch (error) {

        message.textContent = "Unable to load work orders.";
        message.className = "text-danger";

    }
}

loadWorkOrders();