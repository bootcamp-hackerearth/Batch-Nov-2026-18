const form = document.getElementById("breakdownForm");
const message = document.getElementById("message");
const submitButton = form.querySelector("button[type='submit']");

form.addEventListener("submit", async function (event) {

    event.preventDefault();

    const data = {
        asset_id: document.getElementById("asset_id").value.trim(),
        reported_by: document.getElementById("reported_by").value.trim(),
        symptom: document.getElementById("symptom").value.trim(),
        safety_impact: document.getElementById("safety_impact").value,
        production_impact: document.getElementById("production_impact").value
    };

    submitButton.disabled = true;
    message.className = "alert alert-info mt-3";
    message.textContent = "Submitting breakdown request...";

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/v1/breakdowns",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(data)
            }
        );

        const result = await response.json();

        if (response.ok) {

            message.className = "alert alert-success mt-3";

            message.textContent =
                "Breakdown request created successfully!" +
                "\nRequest ID: " + result.request_id +
                "\nWork Order ID: " + result.wo_id +
                "\nPriority: " + result.priority +
                "\nDue By: " + result.due_by;

            form.reset();

        } else {

            message.className = "alert alert-danger mt-3";
            message.textContent = result.error || "Request failed.";

        }

    } catch (error) {

        message.className = "alert alert-danger mt-3";
        message.textContent = "Unable to submit request. Check the backend server.";

    } finally {

        submitButton.disabled = false;

    }

});