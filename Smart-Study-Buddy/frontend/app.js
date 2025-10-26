// Constants
const API_URL = "http://localhost:8000";
const fileInput = document.getElementById("fileInput");
const dropZone = document.getElementById("dropZone");
const fileName = document.getElementById("fileName");
const questionInput = document.getElementById("questionInput");
const askButton = document.getElementById("askButton");
const chatMessages = document.getElementById("chatMessages");
const uploadStatus = document.getElementById("uploadStatus");
const sourcesList = document.getElementById("sourcesList");
const sampleQuestions = document.getElementById("sampleQuestions");

// Session management
let sessionId =
  localStorage.getItem("smartStudySessionId") || generateSessionId();
localStorage.setItem("smartStudySessionId", sessionId);

function generateSessionId() {
  return (
    "session_" + Date.now() + "_" + Math.random().toString(36).substr(2, 9)
  );
}

// Debug logging
console.log("Session ID:", sessionId);

// Sample questions for demo
const SAMPLE_QUESTIONS = [
  "What are the main topics covered in this document?",
  "Can you summarize the key points from page 1?",
  "What are the conclusions drawn in the final section?",
];

// Event Listeners
dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.style.borderColor = "#2ecc71";
});

dropZone.addEventListener("dragleave", () => {
  dropZone.style.borderColor = "#3498db";
});

dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  const file = e.dataTransfer.files[0];
  handleFile(file);
});

fileInput.addEventListener("change", (e) => {
  const file = e.target.files[0];
  handleFile(file);
});

askButton.addEventListener("click", askQuestion);
questionInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter") {
    askQuestion();
  }
});

// Initialize sample questions
SAMPLE_QUESTIONS.forEach((question) => {
  const btn = document.createElement("button");
  btn.className = "sample-question";
  btn.textContent = question;
  btn.onclick = () => {
    questionInput.value = question;
    askQuestion();
  };
  sampleQuestions.appendChild(btn);
});

// Functions
async function handleFile(file) {
  if (!file || !file.name.toLowerCase().endsWith(".pdf")) {
    alert("Please upload a PDF file");
    return;
  }

  fileName.textContent = `Selected file: ${file.name}`;
  uploadStatus.textContent = "Uploading and processing...";
  uploadStatus.className = "status loading";

  const formData = new FormData();
  formData.append("file", file);

  try {
    console.log("Uploading PDF with session ID:", sessionId);
    const response = await fetch(`${API_URL}/upload_pdf`, {
      method: "POST",
      headers: {
        "X-Session-ID": sessionId,
      },
      body: formData,
    });

    console.log("Upload response status:", response.status);
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      console.error("Upload error:", errorData);
      throw new Error(errorData.detail || "Upload failed");
    }

    const data = await response.json();
    console.log("Upload success data:", data);

    // Update session ID if provided by server
    if (data.session_id && data.session_id !== sessionId) {
      sessionId = data.session_id;
      localStorage.setItem("smartStudySessionId", sessionId);
      console.log("Updated session ID to:", sessionId);
    }

    uploadStatus.textContent = `Success! Processed ${data.chunks} chunks from ${data.pages} pages.`;
    uploadStatus.className = "status success";
    questionInput.disabled = false;
    askButton.disabled = false;

    addMessage(
      "System",
      "PDF uploaded successfully! You can now ask questions about the content."
    );
  } catch (error) {
    console.error("Error:", error);
    uploadStatus.textContent = `Failed to upload PDF: ${error.message}`;
    uploadStatus.className = "status error";
  }
}

async function askQuestion() {
  const question = questionInput.value.trim();
  if (!question) return;

  console.log("Asking question with session ID:", sessionId);
  addMessage("User", question);
  questionInput.value = "";
  askButton.disabled = true;
  questionInput.disabled = true;

  try {
    const response = await fetch(`${API_URL}/ask`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Session-ID": sessionId,
      },
      body: JSON.stringify({
        question: question,
        context_size: 3,
      }),
    });

    console.log("Ask response status:", response.status);
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      console.error("Ask error:", errorData);
      throw new Error(errorData.detail || "Failed to get answer");
    }

    const data = await response.json();
    console.log("Ask success data:", data);
    addMessage("Assistant", data.answer);
    updateSources(data.sources);
  } catch (error) {
    console.error("Error:", error);
    addMessage("System", `Sorry, I encountered an error: ${error.message}`);
  } finally {
    askButton.disabled = false;
    questionInput.disabled = false;
    questionInput.focus();
  }
}

function addMessage(sender, text) {
  const messageDiv = document.createElement("div");
  messageDiv.className = `message ${sender.toLowerCase()}-message`;
  messageDiv.textContent = text;
  chatMessages.appendChild(messageDiv);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function updateSources(sources) {
  sourcesList.innerHTML = "";
  sources.forEach((source, index) => {
    const sourceDiv = document.createElement("div");
    sourceDiv.className = "source-item";
    sourceDiv.innerHTML = `
            <div class="source-header">
                <span class="page-number">Page ${source.page}</span>
                <span class="relevance-score">Relevance: ${(
                  1 - source.score
                ).toFixed(2)}</span>
            </div>
            <div class="source-excerpt">${source.excerpt}</div>
        `;
    sourcesList.appendChild(sourceDiv);
  });

}