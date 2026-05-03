const API_BASE_URL = "http://127.0.0.1:8000";  // try both of these

//const API_BASE_URL = "http://fastapi:8000"; // try both of these

//const API_BASE_URL = "http://host.docker.internal:8000";


document.addEventListener("DOMContentLoaded", () => {
    const fileInput = document.getElementById("file-input");
    const folderInput = document.getElementById("folder-input");
    const fileList = document.getElementById("uploaded-files-list");
    const uploadForm = document.getElementById("upload-form");
    const generateBtn = document.getElementById("generate-btn");
    const downloadBtn = document.getElementById("download-btn");
    const reportContentElement = document.getElementById("report-content");

    let selectedFiles = [];
    let currentQuery = "";

    // show selected filenames and keep track of them
    function displaySelectedFiles(event) {
        const newFiles = Array.from(event.target.files);
    
        newFiles.forEach(file => {
            if (!selectedFiles.some(f => f.name === file.name && f.webkitRelativePath === file.webkitRelativePath)) {
                selectedFiles.push(file);
            }
        });
    
        updateFileList();
    }

    function updateFileList() {
        fileList.innerHTML = "";
        selectedFiles.forEach(file => {
            const item = document.createElement("li");
            item.textContent = file.webkitRelativePath || file.name;
            fileList.appendChild(item);
        });
    }

    // Function to upload files
    async function uploadFiles(event) {
        event.preventDefault();
        if (selectedFiles.length === 0) {
            alert("Please select at least one file or folder.");
            return;
        }
    
        const uploadButton = uploadForm.querySelector("button[type='submit']");
        uploadButton.disabled = true;
        const originalText = uploadButton.textContent;
        uploadButton.textContent = "Uploading...";

        generateBtn.disabled = true;  //  Disable Generate Report until processing finishes
        generateBtn.style.filter = "blur(2px)";
        document.getElementById("status-message").textContent = "Processing files... please wait.";
    
        const formData = new FormData();
        selectedFiles.forEach(file => {
            const relativePath = file.webkitRelativePath || file.name;
            formData.append("files", file, relativePath);
        });
    
        try {
            const response = await fetch(`${API_BASE_URL}/corpus/uploadfiles`, {
                method: "POST",
                body: formData,
            });
    
            if (!response.ok) {
                console.error("Upload error:", response.statusText);
                alert("Upload failed. Please try again.");
            } else {
                const result = await response.json();
                alert(result.message);
                fetchFiles();
                checkProcessingStatus(); // 🔁 Start polling after upload
            }
        } catch (error) {
            console.error("Upload failed:", error);
            alert("Upload failed due to a network error.");
        } finally {
            uploadButton.disabled = false;
            uploadButton.textContent = originalText;
        }
    }

    function checkProcessingStatus() {
        const statusMessage = document.getElementById("status-message");
        const progressBar = document.getElementById("progress-bar");

    // Initial UI state while processing
        generateBtn.disabled = true;
        generateBtn.style.filter = "blur(2px)";
        statusMessage.textContent = "Processing files... please wait.";
        progressBar.style.display = "block";
        progressBar.value = 0;
    
        const interval = setInterval(async () => {
            try {
                const res = await fetch(`${API_BASE_URL}/corpus/processing-status`);
                const { processing, progress } = await res.json();
    
                // prevent setting invalid values
                const safeProgress = isFinite(progress) && progress >= 0 ? progress : 0;
                progressBar.value = safeProgress;
    
                console.log("Progress bar value:", safeProgress);
    
                if (!processing) {
                    clearInterval(interval);
                    generateBtn.disabled = false;
                    generateBtn.style.filter = "none";
                    statusMessage.textContent = "Processing complete!";
                    progressBar.value = 100;
    
                    setTimeout(() => {
                        progressBar.style.display = "none";
                        statusMessage.textContent = "";
                    }, 2000);
                } else {
                    console.log("Still processing...");
                }
            } catch (err) {
                console.error("Failed to check processing status:", err);
                statusMessage.textContent = "Error checking processing status.";
                clearInterval(interval);
            }
        }, 2000);
    }          
    

    // Function to fetch uploaded files
    async function fetchFiles() {
        try {
            const response = await fetch(`${API_BASE_URL}/corpus/list`);
            if (!response.ok) {
                console.error("Failed to fetch files:", response.statusText);
                return;
            }

            const data = await response.json();
            fileList.innerHTML = ""; // Clear list before repopulating

            data.files.forEach(file => {
                const listItem = document.createElement("li");
                listItem.textContent = file;
                fileList.appendChild(listItem);
            });
        } catch (error) {
            console.error("Failed to fetch files:", error);
        }
    }

    // Function to generate a report and trigger download
    async function generateReport() {
        const query = document.getElementById("query-input").value.trim();
        currentQuery = query;
        const pageCount = parseInt(document.getElementById("page-count").value) || 3;

        if (!query) {
            alert("Please enter a query.");
            return;
        }

        reportContentElement.innerText = "Generating report...";
        downloadBtn.style.display = "none";

        try {
            // Generate and display the report content on the page
            const response = await fetch(`${API_BASE_URL}/report/generate`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ query: query, template: "default", length: pageCount })
            });

            if (!response.ok || !response.body) {
                throw new Error("Report generation failed.");
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let reportText = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                const chunk = decoder.decode(value, { stream: true });
                reportText += chunk;
                reportContentElement.innerText = reportText;
            }

            setTimeout(() => {
                triggerDownload();
            }, 1500);

        } catch (error) {
            console.error("Error generating report:", error);
            reportContentElement.innerText = "An error occurred while generating the report.";
        }
    }

    async function triggerDownload() {
        try {
            const response = await fetch(`${API_BASE_URL}/report/download`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ query: currentQuery, template: "default", length: 3 })  // You can make this dynamic
            });
    
            if (!response.ok) {
                console.error("Download failed:", response.statusText);
                return;
            }
    
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = "Research_Report.docx";
            document.body.appendChild(a);
            a.click();
            a.remove();
            window.URL.revokeObjectURL(url);
            downloadBtn.style.display = "inline-block";
        } catch (error) {
            console.error("Error auto-downloading Word doc:", error);
        }
    }
    

    // Event listeners
    fileInput.addEventListener("change", displaySelectedFiles);
    folderInput.addEventListener("change", displaySelectedFiles);
    uploadForm.addEventListener("submit", uploadFiles);
    generateBtn.addEventListener("click", generateReport);
});
