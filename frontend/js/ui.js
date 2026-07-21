import {PARTIALS, ASSISTANT_NAME} from "./config.js";
import {getElements} from "./dom.js";
import {state} from "./state.js";

export async function loadPartials() {
    await Promise.all(PARTIALS.map(async item => {
        const mount = document.getElementById(item.mountId);
        const response = await fetch(item.url);
        if (!response.ok) throw new Error(`Could not load ${item.url}`);
        mount.innerHTML = await response.text();
    }));
}

export function showToast(message, error = false) {
    const toast = document.createElement("div");
    toast.className = `toast ${error ? "error" : ""}`;
    toast.textContent = message;
    getElements().toastContainer.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

export function showThinking() {
    hideThinking();
    const article = document.createElement("article");
    article.id = "thinkingMessage";
    article.className = "message assistant-message";
    article.innerHTML = `
        <div class="avatar">SA</div>
        <div class="message-content">
            <div class="message-meta"><strong>${ASSISTANT_NAME}</strong><span>Processing</span></div>
            <div class="message-bubble">Thinking
                <span class="thinking-dots"><i></i><i></i><i></i></span>
            </div>
        </div>`;
    getElements().messages.appendChild(article);
}

export function hideThinking() {
    document.getElementById("thinkingMessage")?.remove();
}

export function setRequestInProgress(active) {
    state.requestInProgress = active;
    const e = getElements();
    e.messageInput.disabled = active;
    e.fileInput.disabled = active;
    e.attachButton.disabled = active;
    e.sendButton.disabled = active;
    e.sendButton.textContent = active ? "Working..." : "Send ➤";
}

export function initializeKeyboardShortcuts(startNewSession, closeKnowledge) {
    document.addEventListener("keydown", event => {
        if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
            event.preventDefault();
            getElements().messageInput.focus();
        }
        if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "n") {
            event.preventDefault();
            startNewSession();
        }
        if (event.key === "Escape") closeKnowledge();
    });
}
