import {ASSISTANT_NAME} from "./config.js";
import {formatFileSize, getElements} from "./dom.js";
import {generateDocument} from "./api.js";
import {state} from "./state.js";
import {showToast} from "./ui.js";

export function renderConversation(messages) {
    getElements().messages.innerHTML = "";
    if (!messages.length) {
        addMessage("assistant", "This session is empty.");
        return;
    }
    messages.forEach(message => addMessage(
        message.role,
        message.content,
        message.attachments || [],
        message.created_at || "",
        message.message_id || null,
    ));
}

export function addMessage(
    role,
    content,
    attachments = [],
    createdAt = "",
    messageId = null,
) {
    const article = document.createElement("article");
    article.className = `message ${role}-message`;
    article.innerHTML = `
        <div class="avatar">${role === "user" ? "YOU" : "SA"}</div>
        <div class="message-content">
            <div class="message-meta">
                <strong>${role === "user" ? "You" : ASSISTANT_NAME}</strong>
                <span>${createdAt ? new Date(createdAt).toLocaleString() : ""}</span>
            </div>
            <div class="message-bubble"></div>
        </div>`;

    article.querySelector(".message-bubble").textContent = content || "";
    renderMessageAttachments(article, attachments);

    if (role === "assistant" && messageId) {
        renderGenerateActions(article, messageId);
    }

    getElements().messages.appendChild(article);
    article.scrollIntoView({block: "end"});
    return article;
}

function renderMessageAttachments(article, attachments) {
    if (!attachments.length) return;

    const container = document.createElement("div");
    container.className = "message-attachments";

    attachments.forEach(attachment => {
        const link = document.createElement("a");
        link.className = "attachment-card";
        link.href = attachment.view_url || attachment.download_url;
        link.target = "_blank";
        link.rel = "noopener";

        if (attachment.is_image) {
            const image = document.createElement("img");
            image.src = attachment.view_url;
            image.alt = attachment.original_name;
            link.appendChild(image);
        } else {
            const icon = document.createElement("span");
            icon.className = "attachment-card-icon";
            icon.textContent = attachment.kind === "generated" ? "⬇" : "📄";
            link.appendChild(icon);
        }

        const info = document.createElement("span");
        info.className = "attachment-card-info";
        info.innerHTML = `
            <strong>${attachment.original_name}</strong>
            <small>${attachment.content_type || "file"} · ${formatFileSize(attachment.size_bytes)}</small>`;
        link.appendChild(info);
        container.appendChild(link);
    });

    article.querySelector(".message-content").appendChild(container);
}

function renderGenerateActions(article, messageId) {
    const actions = document.createElement("div");
    actions.className = "message-actions";
    ["docx", "pdf", "md", "txt", "json"].forEach(type => {
        const button = document.createElement("button");
        button.className = "message-action";
        button.type = "button";
        button.textContent = `Download ${type.toUpperCase()}`;
        button.onclick = () => generateFromMessage(messageId, type);
        actions.appendChild(button);
    });
    article.querySelector(".message-content").appendChild(actions);
}

async function generateFromMessage(messageId, type) {
    try {
        const result = await generateDocument({
            session_id: state.sessionId,
            title: `Sir Askalott response`,
            document_type: type,
            source: "message",
            message_id: messageId,
        });
        window.location.href = result.download_url;
        showToast(`${type.toUpperCase()} generated.`);
    } catch (error) {
        showToast(error.message, true);
    }
}
