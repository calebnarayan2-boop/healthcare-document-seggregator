
const API = "http://127.0.0.1:8000";

// Upload document
async function uploadDocument() {
    const fileInput = document.getElementById("fileInput");
    const status = document.getElementById("uploadStatus");

    if (!fileInput.files.length) {
        status.innerText = "Please select a document first.";
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    status.innerText = "Uploading and analysing document...";

    try {
        const response = await fetch(API + "/upload", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok || result.error) {
            throw new Error(result.detail || result.error || "Upload failed");
        }

        const displayType = result.modality
            ? getScanName(result.modality)
            : result.category;

        status.innerText =
            "Uploaded successfully! Type: " + displayType;

        fileInput.value = "";
        loadDocuments();

    } catch (error) {
        status.innerText = "Error: " + error.message;
    }
}


// Convert modality into display name
function getScanName(modality) {
    const scanNames = {
        "MRI": "MRI Scan",
        "CT": "CT Scan",
        "US": "Ultrasound Scan",
        "XRAY": "X-Ray Scan"
    };

    return scanNames[modality] || modality + " Scan";
}


// Load documents
async function loadDocuments() {
    try {
        const response = await fetch(API + "/documents");
        const documents = await response.json();

        const list = document.getElementById("documentList");
        list.innerHTML = "";

        let prescriptions = 0;
        let labReports = 0;

        documents.forEach(doc => {
            if (doc.category === "Prescriptions") prescriptions++;
            if (doc.category === "Lab Reports") labReports++;

            const row = document.createElement("tr");

            const filename = document.createElement("td");
            filename.textContent = doc.filename;

            const category = document.createElement("td");

            if (doc.modality) {
                category.textContent = getScanName(doc.modality);
            } else {
                category.textContent = doc.category;
            }

            const date = document.createElement("td");
            date.textContent = doc.upload_date;

            const action = document.createElement("td");

            const deleteBtn = document.createElement("button");
            deleteBtn.textContent = "Delete";
            deleteBtn.className = "delete-btn";
            deleteBtn.onclick = () => deleteDocument(doc.id);

            action.appendChild(deleteBtn);
            row.append(filename, category, date, action);
            list.appendChild(row);
        });

        if (documents.length === 0) {
            list.innerHTML =
                "<tr><td colspan='4'>No documents uploaded yet.</td></tr>";
        }

        document.getElementById("totalDocuments").innerText =
            documents.length;

        document.getElementById("prescriptions").innerText =
            prescriptions;

        document.getElementById("labReports").innerText =
            labReports;

    } catch (error) {
        console.log("Could not load documents:", error);
    }
}


// Delete document
async function deleteDocument(id) {
    if (!confirm("Are you sure you want to delete this document?")) {
        return;
    }

    try {
        const response = await fetch(
            API + "/documents/" + id,
            { method: "DELETE" }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Delete failed");
        }

        alert("Document deleted successfully!");
        loadDocuments();

    } catch (error) {
        alert("Error: " + error.message);
    }
}


// Chatbot
async function sendQuestion() {
    const input = document.getElementById("question");
    const chat = document.getElementById("chatMessages");

    const question = input.value.trim();

    if (!question) return;

    const userMessage = document.createElement("div");
    userMessage.className = "message";
    userMessage.textContent = "You: " + question;
    chat.appendChild(userMessage);

    input.value = "";

    const botMessage = document.createElement("div");
    botMessage.className = "message";
    botMessage.textContent = "IndusAyush AI: Thinking...";
    chat.appendChild(botMessage);

    chat.scrollTop = chat.scrollHeight;

    try {
        const response = await fetch(
            API + "/chat?question=" + encodeURIComponent(question),
            { method: "POST" }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Chat request failed");
        }

        botMessage.textContent =
            "IndusAyush AI: " + result.answer;

    } catch (error) {
        botMessage.textContent =
            "IndusAyush AI: Error connecting to the server.";
    }

    chat.scrollTop = chat.scrollHeight;
}


// Start dashboard
loadDocuments();
