const scrapeForm = document.getElementById("scrapeForm");
const websiteUrl = document.getElementById("websiteUrl");
const scrapeButton = document.getElementById("scrapeButton");
const message = document.getElementById("message");

const totalJobs = document.getElementById("totalJobs");
const runningJobs = document.getElementById("runningJobs");
const completedJobs = document.getElementById("completedJobs");

const emptyState = document.getElementById("emptyState");
const jobDetails = document.getElementById("jobDetails");

const batchIdElement = document.getElementById("batchId");
const batchStatusElement = document.getElementById("batchStatus");
const progressBar = document.getElementById("progressBar");
const progressText = document.getElementById("progressText");

const refreshButton = document.getElementById("refreshButton");
const resultsButton = document.getElementById("resultsButton");
const downloadButton = document.getElementById("downloadButton");
const resultsOutput = document.getElementById("resultsOutput");

let currentBatchId = null;
let pollingTimer = null;
let currentStatus = "";
let jobCount = 0;
let completedCount = 0;

function showMessage(text, type = "info") {
    message.textContent = text;

    message.style.color =
        type === "error" ? "#dc2626" :
        type === "success" ? "#15803d" :
        "#2563eb";
}

function isTerminal(status) {
    return ["completed", "failed", "cancelled"].includes(
        String(status || "").toLowerCase()
    );
}

function updateStatistics() {
    totalJobs.textContent = jobCount;

    runningJobs.textContent =
        currentBatchId && !isTerminal(currentStatus) ? 1 : 0;

    completedJobs.textContent = completedCount;
}

function calculateProgress(data) {
    const progress = data.progress || {};

    const succeeded = Number(progress.succeeded || 0);
    const failed = Number(progress.failed || 0);
    const pending = Number(progress.pending || 0);

    const total = succeeded + failed + pending;

    if (total > 0) {
        return Math.round(
            ((succeeded + failed) / total) * 100
        );
    }

    return isTerminal(data.status) ? 100 : 0;
}

async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);

    let data;

    try {
        data = await response.json();
    } catch {
        throw new Error("Invalid response received from backend.");
    }

    if (!response.ok) {
        throw new Error(
            data.detail || "Something went wrong."
        );
    }

    return data;
}

// Submit scraping job
scrapeForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const url = websiteUrl.value.trim();

    if (!url) {
        showMessage("Please enter a website URL.", "error");
        return;
    }

    stopPolling();

    scrapeButton.disabled = true;
    resultsButton.disabled = true;
    downloadButton.disabled = true;

    showMessage("Submitting scraping request...");

    try {
        const data = await apiRequest("/api/scrape", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ url })
        });

        if (!data.batch_id) {
            throw new Error("Batch ID was not returned by Context.dev.");
        }

        currentBatchId = data.batch_id;
        currentStatus = data.status || "submitted";

        jobCount++;

        emptyState.classList.add("hidden");
        jobDetails.classList.remove("hidden");

        batchIdElement.textContent = currentBatchId;
        batchStatusElement.textContent = currentStatus;

        progressBar.style.width = "0%";
        progressText.textContent = "0%";

        resultsOutput.textContent =
            "Waiting for scraping results...";

        updateStatistics();

        showMessage(
            "Scraping job submitted successfully.",
            "success"
        );

        await checkBatchStatus();

        startPolling();

    } catch (error) {
        showMessage(error.message, "error");
    } finally {
        scrapeButton.disabled = false;
    }
});

// Check batch status
async function checkBatchStatus() {
    if (!currentBatchId) return;

    try {
        const data = await apiRequest(
            `/api/batches/${encodeURIComponent(currentBatchId)}`
        );

        currentStatus = data.status || "unknown";

        batchStatusElement.textContent = currentStatus;

        const progress = calculateProgress(data);

        progressBar.style.width = `${progress}%`;
        progressText.textContent = `${progress}%`;

        updateStatistics();

        if (isTerminal(currentStatus)) {
            stopPolling();

            if (currentStatus.toLowerCase() === "completed") {
                completedCount++;

                resultsButton.disabled = false;

                showMessage(
                    "Scraping completed successfully. Retrieve your results.",
                    "success"
                );
            } else {
                showMessage(
                    `Scraping job ended with status: ${currentStatus}`,
                    "error"
                );
            }

            updateStatistics();
        }

    } catch (error) {
        showMessage(error.message, "error");
    }
}

// Automatic status polling every 10 seconds
function startPolling() {
    stopPolling();

    if (isTerminal(currentStatus)) {
        return;
    }

    pollingTimer = setInterval(() => {
        checkBatchStatus();
    }, 10000);
}

function stopPolling() {
    if (pollingTimer) {
        clearInterval(pollingTimer);
        pollingTimer = null;
    }
}

// Manually refresh status
refreshButton.addEventListener("click", async () => {
    if (!currentBatchId) {
        showMessage("No scraping job available.", "error");
        return;
    }

    await checkBatchStatus();
});

// Retrieve raw scraping results
resultsButton.addEventListener("click", async () => {
    if (!currentBatchId) return;

    resultsButton.disabled = true;

    resultsOutput.textContent =
        "Retrieving raw scraping results...";

    try {
        const data = await apiRequest(
            `/api/batches/${encodeURIComponent(currentBatchId)}/results`
        );

        resultsOutput.textContent = JSON.stringify(
            data.results,
            null,
            4
        );

        downloadButton.disabled = false;

        showMessage(
            `Successfully retrieved ${data.total_records} records.`,
            "success"
        );

    } catch (error) {
        resultsOutput.textContent = error.message;

        showMessage(error.message, "error");

    } finally {
        resultsButton.disabled = false;
    }
});

// Download JSON results
downloadButton.addEventListener("click", () => {
    if (!currentBatchId) return;

    const downloadUrl =
        `/api/download/${encodeURIComponent(currentBatchId)}`;

    const link = document.createElement("a");

    link.href = downloadUrl;
    link.download = `${currentBatchId}_results.json`;

    document.body.appendChild(link);
    link.click();
    link.remove();
});

// Backend health check
async function checkBackendHealth() {
    try {
        const data = await apiRequest("/api/health");

        if (!data.api_key_configured) {
            showMessage(
                "Context.dev API key is not configured.",
                "error"
            );
            return;
        }

        showMessage(
            "Backend connected successfully.",
            "success"
        );

    } catch (error) {
        showMessage(
            "Backend connection failed: " + error.message,
            "error"
        );
    }
}

// Initialize dashboard
updateStatistics();
checkBackendHealth();