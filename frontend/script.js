// ---------------------------------------------------------------------------
// Configuration
// ---------------------------------------------------------------------------
// Change this to your deployed backend URL once you deploy it.
// While testing locally, keep it as http://127.0.0.1:5000
const API_BASE_URL = "https://ai-query-assistant-pds4.onrender.com";

// ---------------------------------------------------------------------------
// Elements
// ---------------------------------------------------------------------------
const chatWindow = document.getElementById("chatWindow");
const queryForm = document.getElementById("queryForm");
const queryInput = document.getElementById("queryInput");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");
const errorBanner = document.getElementById("errorBanner");

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function addMessage(text, role) {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}`;
  const bubble = document.createElement("span");
  bubble.className = "bubble";
  bubble.textContent = text;
  wrapper.appendChild(bubble);
  chatWindow.appendChild(wrapper);
  chatWindow.scrollTop = chatWindow.scrollHeight;
  return wrapper;
}

function showError(message) {
  errorBanner.textContent = message;
  errorBanner.hidden = false;
}

function hideError() {
  errorBanner.hidden = true;
}

function setLoading(isLoading) {
  sendBtn.disabled = isLoading;
  queryInput.disabled = isLoading;
}

// ---------------------------------------------------------------------------
// Core logic
// ---------------------------------------------------------------------------

async function sendQuery(userText) {
  hideError();
  addMessage(userText, "user");

  const typingBubble = addMessage("Thinking...", "assistant typing");
  setLoading(true);

  try {
    const response = await fetch(`${API_BASE_URL}/api/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include", // sends the session cookie so history works
      body: JSON.stringify({ query: userText }),
    });

    // Try to parse JSON even on error responses, since our backend
    // always returns JSON error bodies.
    const data = await response.json().catch(() => null);

    typingBubble.remove();

    if (!response.ok) {
      const message = data && data.error ? data.error : `Request failed (${response.status})`;
      throw new Error(message);
    }

    addMessage(data.response, "assistant");
  } catch (err) {
    typingBubble.remove();
    // Network errors (server down, no internet, CORS issue) land here too.
    showError(err.message || "Something went wrong. Please try again.");
  } finally {
    setLoading(false);
  }
}

async function clearHistory() {
  hideError();
  try {
    await fetch(`${API_BASE_URL}/api/history`, {
      method: "DELETE",
      credentials: "include",
    });
    chatWindow.innerHTML = "";
    addMessage("Chat history cleared. Ask me anything!", "assistant");
  } catch (err) {
    showError("Could not clear history. Is the backend running?");
  }
}

// ---------------------------------------------------------------------------
// Event listeners
// ---------------------------------------------------------------------------

queryForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = queryInput.value.trim();
  if (!text) return;
  queryInput.value = "";
  sendQuery(text);
});

clearBtn.addEventListener("click", clearHistory);
