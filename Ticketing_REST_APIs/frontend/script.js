const form = document.getElementById("ticketForm");
const result = document.getElementById("result");
const submitButton = document.getElementById("submitButton");

const statusForm = document.getElementById("statusForm");
const statusResult = document.getElementById("statusResult");
const statusButton = document.getElementById("statusButton");


form.addEventListener("submit", async (event) => {
    event.preventDefault();

    result.textContent = "";
    result.className = "result";
    submitButton.disabled = true;
    submitButton.textContent = "Creating ticket...";

    const ticketData = {
        name: document.getElementById("name").value.trim(),
        email: document.getElementById("email").value.trim(),
        subject: document.getElementById("subject").value.trim(),
        message: document.getElementById("message").value.trim()
    };

    try {
        const response = await fetch("/api/tickets", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(ticketData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Ticket creation failed.");
        }

        result.className = "result success";

        const heading = document.createElement("h3");
        heading.textContent = "Ticket submitted successfully!";

        const ticketId = document.createElement("p");
        ticketId.textContent =
            `Your osTicket Ticket ID: ${data.ticket_id}`;

        const message = document.createElement("p");
        message.textContent = data.message;

        result.replaceChildren(heading, ticketId, message);
        form.reset();

    } catch (error) {
        result.className = "result error";
        result.textContent = error.message;

    } finally {
        submitButton.disabled = false;
        submitButton.textContent = "Submit Support Ticket";
    }
});


statusForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    statusResult.textContent = "";
    statusResult.className = "result";
    statusButton.disabled = true;
    statusButton.textContent = "Checking status...";

    const ticketId = document.getElementById("ticketId").value.trim();

    try {
        const response = await fetch(
            `/api/tickets/${encodeURIComponent(ticketId)}/status`
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to check ticket status.");
        }

        statusResult.className = "result success";

        const heading = document.createElement("h3");
        heading.textContent = "Ticket Status";

        const idText = document.createElement("p");
        idText.textContent = `Ticket ID: ${data.ticket_id}`;

        const statusText = document.createElement("p");
        statusText.textContent = `Current Status: ${data.status}`;

        statusResult.replaceChildren(heading, idText, statusText);

    } catch (error) {
        statusResult.className = "result error";
        statusResult.textContent = error.message;

    } finally {
        statusButton.disabled = false;
        statusButton.textContent = "Check Status";
    }
});