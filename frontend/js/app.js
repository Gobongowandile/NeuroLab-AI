
const fileInput = document.getElementById("fileInput");
const uploadButton = document.getElementById("uploadButton");

// Read a CSV line, including values containing quoted commas.
function parseCSVLine(line) {
    const values = [];
    let value = "";
    let insideQuotes = false;

    for (let i = 0; i < line.length; i++) {
        const character = line[i];

        if (character === '"') {
            if (insideQuotes && line[i + 1] === '"') {
                value += '"';
                i++;
            } else {
                insideQuotes = !insideQuotes;
            }
        } else if (character === "," && !insideQuotes) {
            values.push(value);
            value = "";
        } else {
            value += character;
        }
    }

    values.push(value);
    return values;
}

// Prevent dataset values from being interpreted as HTML.
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

uploadButton.addEventListener("click", function () {

    const file = fileInput.files[0];

    if (!file) {
        document.getElementById("message").textContent =
            "Please select a CSV file first.";
        return;
    }

    const reader = new FileReader();

    reader.onload = function (event) {

        const content = event.target.result.replace(/^\uFEFF/, "");

        const lines = content.split(/\r?\n/);

        const headers = parseCSVLine(lines[0]);

        const dataRows = lines
            .slice(1)
            .filter(line => line.trim() !== "")
            .map(line => parseCSVLine(line));

        document.getElementById("datasetCount").textContent = "1";
        document.getElementById("rowCount").textContent = dataRows.length;
        document.getElementById("columnCount").textContent = headers.length;

        document.getElementById("message").textContent =
            "Dataset successfully loaded: " + file.name;

        // Display dataset preview.
        let table = "<table><thead><tr>";

        headers.forEach(header => {
            table += "<th>" + escapeHTML(header) + "</th>";
        });

        table += "</tr></thead><tbody>";

        dataRows.slice(0, 5).forEach(row => {
            table += "<tr>";

            row.forEach(value => {
                table += "<td>" + escapeHTML(value) + "</td>";
            });

            table += "</tr>";
        });

        table += "</tbody></table>";

        document.getElementById("preview").innerHTML = table;

        // Duplicate Record Analysis.
        const seen = new Map();
        const duplicateRecords = [];

        dataRows.forEach((row, index) => {

            const signature = JSON.stringify(row);

            if (seen.has(signature)) {

                duplicateRecords.push({
                    originalRow: seen.get(signature),
                    duplicateRow: index + 1,
                    record: row
                });

            } else {
                seen.set(signature, index + 1);
            }
        });

        const duplicateCount = duplicateRecords.length;

        const duplicatePercentage = dataRows.length > 0
            ? (duplicateCount / dataRows.length) * 100
            : 0;

        document.getElementById("duplicateCount").textContent =
            duplicateCount;

        document.getElementById("duplicatePercentage").textContent =
            duplicatePercentage.toFixed(2) + "%";

        // Show the duplicate analysis section.
        document.getElementById("duplicateSection").hidden = false;

        // Display duplicate records.
        const duplicateTable = document.getElementById("duplicateTable");

        if (duplicateCount === 0) {

            duplicateTable.textContent =
                "No duplicate records found in this dataset.";

        } else {

            let duplicateHTML = "<table><thead><tr>";

            duplicateHTML += "<th>Original Row</th>";
            duplicateHTML += "<th>Duplicate Row</th>";

            headers.forEach(header => {
                duplicateHTML += "<th>" + escapeHTML(header) + "</th>";
            });

            duplicateHTML += "</tr></thead><tbody>";

            duplicateRecords.forEach(duplicate => {

                duplicateHTML += "<tr>";

                duplicateHTML += "<td>" + duplicate.originalRow + "</td>";
                duplicateHTML += "<td>" + duplicate.duplicateRow + "</td>";

                duplicate.record.forEach(value => {
                    duplicateHTML += "<td>" + escapeHTML(value) + "</td>";
                });

                duplicateHTML += "</tr>";
            });

            duplicateHTML += "</tbody></table>";

            duplicateTable.innerHTML = duplicateHTML;
        }
    };

    reader.onerror = function () {
        document.getElementById("message").textContent =
            "Unable to read the selected file.";
    };

    reader.readAsText(file);
});
