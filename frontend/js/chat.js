import {sendChat} from "./api.js";
import {initializeAttachments, takeSelectedFiles} from "./attachments.js";
import {getElements} from "./dom.js";
import {addMessage} from "./messages.js";
import {refreshDashboard} from "./dashboard.js";
import {refreshSessions} from "./sessions.js";
import {state} from "./state.js";
import {hideThinking, setRequestInProgress, showThinking, showToast} from "./ui.js";

export function initializeChat() {
    const e = getElements();
    initializeAttachments();
    e.chatForm.onsubmit = sendMessage;
    e.messageInput.onkeydown = event => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            e.chatForm.requestSubmit();
        }
    };
}

async function sendMessage(event) {
    event.preventDefault();
    const e = getElements();
    const message = e.messageInput.value.trim();
    if (!message && !state.selectedFiles.length) return;

    const files = takeSelectedFiles();
    addMessage(
        "user",
        message || "Analyze the uploaded files.",
        files.map(file => ({
            original_name: file.name,
            content_type: file.type,
            size_bytes: file.size,
            is_image: file.type.startsWith("image/"),
            view_url: URL.createObjectURL(file),
        })),
    );

    e.messageInput.value = "";
    setRequestInProgress(true);
    showThinking();

    const formData = new FormData();
    formData.append("message", message);
    formData.append("session_id", state.sessionId);
    files.forEach(file => formData.append("files", file));

    try {
        const data = await sendChat(formData);
        hideThinking();
        addMessage(
            "assistant",
            data.reply,
            [],
            "",
            data.assistant_message_id,
        );
        await refreshDashboard();
        await refreshSessions();
    } catch (error) {
        hideThinking();
        addMessage("assistant", `Error: ${error.message}`);
        showToast(error.message, true);
    } finally {
        setRequestInProgress(false);
        e.messageInput.focus();
    }
}
