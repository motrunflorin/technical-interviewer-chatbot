import {
    createSessionRequest,
    deleteSessionRequest,
    getSession,
    listSessions,
} from "./api.js";
import {getElements} from "./dom.js";
import {renderConversation} from "./messages.js";
import {applyDashboard} from "./dashboard.js";
import {rememberSession, state} from "./state.js";
import {showToast} from "./ui.js";

export async function initializeSessions() {
    const e = getElements();
    e.newSessionButton.onclick = startNewSession;
    e.sessionSelect.onchange = () => openSession(e.sessionSelect.value);
    e.sessionList.onclick = event => {
        const item = event.target.closest(".session-item");
        if (item) openSession(item.dataset.sessionId);
    };
    e.deleteSessionButton.onclick = deleteCurrentSession;

    const sessions = await refreshSessions();
    const target = sessions.some(x => x.session_id === state.sessionId)
        ? state.sessionId
        : sessions[0]?.session_id;

    if (target) await openSession(target);
    else await startNewSession();
}

export async function refreshSessions() {
    state.sessions = await listSessions();
    renderSessionControls();
    return state.sessions;
}

export async function startNewSession() {
    const data = await createSessionRequest();
    await refreshSessions();
    await openSession(data.session_id);
}

export async function openSession(sessionId) {
    if (!sessionId) return;
    const version = ++state.sessionLoadVersion;
    const data = await getSession(sessionId);
    if (version !== state.sessionLoadVersion) return;

    rememberSession(sessionId);
    getElements().sessionLabel.textContent = data.session.title;
    getElements().chatTitle.textContent = data.session.title;
    renderConversation(data.messages || []);
    applyDashboard(data.dashboard || {});
    renderSessionControls();
}

function renderSessionControls() {
    const e = getElements();
    e.sessionSelect.innerHTML = "";
    e.sessionList.innerHTML = "";

    state.sessions.forEach(session => {
        const option = document.createElement("option");
        option.value = session.session_id;
        option.textContent = session.title;
        e.sessionSelect.appendChild(option);

        const button = document.createElement("button");
        button.className = "session-item";
        button.type = "button";
        button.dataset.sessionId = session.session_id;
        button.classList.toggle("active", session.session_id === state.sessionId);
        button.innerHTML = `
            <span class="session-item-title">${session.title}</span>
            <span class="session-item-preview">${session.last_message_preview || "No messages"}</span>
            <span class="session-item-meta">${session.message_count || 0} messages</span>`;
        e.sessionList.appendChild(button);
    });

    e.sessionSelect.value = state.sessionId;
}

async function deleteCurrentSession() {
    if (!state.sessionId) return;
    if (!confirm("Delete the current session and all its messages?")) return;

    await deleteSessionRequest(state.sessionId);
    rememberSession("");
    const sessions = await refreshSessions();
    if (sessions.length) await openSession(sessions[0].session_id);
    else await startNewSession();
    showToast("Session deleted.");
}
