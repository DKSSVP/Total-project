const API_BASE_URL = "http://127.0.0.1:8000";

let assets = [];
let activeStatus = "all";

const assetTable = document.getElementById("assetTable");
const searchInput = document.getElementById("searchInput");
const filterButtons = document.querySelectorAll(".filter-btn");

function getName(value, fallback = "Unknown") {
    if (typeof value === "string") {
        return value;
    }

    if (value && typeof value === "object") {
        return value.name || value.username || fallback;
    }

    return fallback;
}

function normalizeAsset(asset) {
    return {
        id: asset.id ?? "N/A",
        assetTag: asset.asset_tag || "N/A",
        name: asset.name || "Unnamed Asset",
        category: getName(
            asset.asset_type || asset.category,
            "Uncategorized"
        ),
        status: getName(asset.status, "Unknown"),
        employee: getName(asset.assigned_to, "Unassigned")
    };
}

function getStatusKey(status) {
    const value = String(status).toLowerCase().trim();

    if (value.includes("available")) {
        return "available";
    }

    if (value.includes("in use") || value.includes("assigned")) {
        return "in use";
    }

    if (
        value.includes("repair") ||
        value.includes("maintenance")
    ) {
        return "repair";
    }

    if (value.includes("transit")) {
        return "in transit";
    }

    if (value.includes("retired")) {
        return "retired";
    }

    return value;
}

function updateDashboard() {
    const counts = {
        total: assets.length,
        available: 0,
        inUse: 0,
        repair: 0,
        transit: 0,
        retired: 0
    };

    assets.forEach(asset => {
        const status = getStatusKey(asset.status);

        if (status === "available") {
            counts.available++;
        } else if (status === "in use") {
            counts.inUse++;
        } else if (status === "repair") {
            counts.repair++;
        } else if (status === "in transit") {
            counts.transit++;
        } else if (status === "retired") {
            counts.retired++;
        }
    });

    document.getElementById("totalAssets").textContent =
        counts.total;

    document.getElementById("availableAssets").textContent =
        counts.available;

    document.getElementById("assignedAssets").textContent =
        counts.inUse;

    document.getElementById("maintenanceAssets").textContent =
        counts.repair;

    document.getElementById("transitAssets").textContent =
        counts.transit;

    document.getElementById("retiredAssets").textContent =
        counts.retired;
}

function createCell(row, value) {
    const cell = document.createElement("td");
    cell.textContent = value;
    row.appendChild(cell);
}

function displayAssets(data) {
    assetTable.innerHTML = "";

    if (data.length === 0) {
        assetTable.innerHTML = `
            <tr>
                <td colspan="6">No matching assets found.</td>
            </tr>
        `;
        updateResultCount(0);
        return;
    }

    data.forEach(asset => {
        const row = document.createElement("tr");

        createCell(row, asset.id);
        createCell(row, asset.assetTag);
        createCell(row, asset.name);
        createCell(row, asset.category);

        const statusCell = document.createElement("td");
        const statusBadge = document.createElement("span");

        const statusClass = getStatusKey(asset.status)
            .replace(/\s+/g, "-");

        statusBadge.className = `status ${statusClass}`;
        statusBadge.textContent = asset.status;

        statusCell.appendChild(statusBadge);
        row.appendChild(statusCell);

        createCell(row, asset.employee);

        assetTable.appendChild(row);
    });

    updateResultCount(data.length);
}

function updateResultCount(count) {
    document.getElementById("assetResultCount").textContent =
        `Showing ${count} of ${assets.length} assets`;

    document.getElementById("inventoryCount").textContent =
        `${assets.length} Total Assets`;
}

function filterAssets() {
    const query = searchInput.value.toLowerCase().trim();

    const filteredAssets = assets.filter(asset => {
        const matchesSearch = [
            asset.id,
            asset.assetTag,
            asset.name,
            asset.category,
            asset.status,
            asset.employee
        ].some(value =>
            String(value).toLowerCase().includes(query)
        );

        const status = getStatusKey(asset.status);

        const matchesStatus =
            activeStatus === "all" ||
            status === activeStatus;

        return matchesSearch && matchesStatus;
    });

    displayAssets(filteredAssets);
}

function setupFilters() {
    filterButtons.forEach(button => {
        button.addEventListener("click", () => {
            filterButtons.forEach(item =>
                item.classList.remove("active")
            );

            button.classList.add("active");

            activeStatus = button.dataset.status;

            filterAssets();
        });
    });
}

async function loadAssets() {
    try {
        assetTable.innerHTML = `
            <tr>
                <td colspan="6">Loading inventory...</td>
            </tr>
        `;

        const response = await fetch(
            `${API_BASE_URL}/api/assets`
        );

        if (!response.ok) {
            throw new Error(
                `Server returned ${response.status}`
            );
        }

        const data = await response.json();

        if (!Array.isArray(data.assets)) {
            throw new Error("Invalid inventory response");
        }

        assets = data.assets.map(normalizeAsset);

        updateDashboard();
        filterAssets();

        console.log(
            `Successfully loaded ${assets.length} ITAMbox assets.`
        );

    } catch (error) {
        console.error("Unable to load assets:", error);

        assetTable.innerHTML = `
            <tr>
                <td colspan="6">
                    Unable to load assets. Please check the backend connection.
                </td>
            </tr>
        `;

        document.getElementById("inventoryCount").textContent =
            "Connection Error";
    }
}

// Search while typing
searchInput.addEventListener("input", filterAssets);

// Status filters
setupFilters();

// Show all assets and reset search/filter
document.getElementById("viewAllBtn").addEventListener("click", () => {
    searchInput.value = "";
    activeStatus = "all";

    filterButtons.forEach(button => {
        button.classList.toggle(
            "active",
            button.dataset.status === "all"
        );
    });

    filterAssets();
});

// Load inventory when page opens
loadAssets();