
const fileInput = document.getElementById("fileInput");
const uploadButton = document.getElementById("uploadButton");

uploadButton.addEventListener("click", function () {

    const file = fileInput.files[0];

    if (!file) {
        document.getElementById("message").textContent =
            "Please select a CSV file first.";
        return;
    }

    const reader = new FileReader();

    reader.onload = function (event) {

        const content = event.target.result;

        const rows = content.trim().split(/\r?\n/);

        const headers = rows[0].split(",");

        const dataRows = rows.slice(1);

        document.getElementById("datasetCount").textContent = "1";

        document.getElementById("rowCount").textContent =
            dataRows.length;

        document.getElementById("columnCount").textContent =
            headers.length;

        document.getElementById("message").textContent =
            "Dataset successfully loaded: " + file.name;

        let table = "<table><thead><tr>";

        headers.forEach(header => {
            table += "<th>" + header + "</th>";
        });

        table += "</tr></thead><tbody>";

        dataRows.slice(0, 5).forEach(row => {

            table += "<tr>";

            row.split(",").forEach(value => {
                table += "<td>" + value + "</td>";
            });

            table += "</tr>";
        });

        table += "</tbody></table>";

        document.getElementById("preview").innerHTML = table;
    };

    reader.readAsText(file);
});
