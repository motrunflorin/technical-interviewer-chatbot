async function parse(response) {
    let payload = {};
    try { payload = await response.json(); } catch { payload = {}; }
    if (!response.ok) {
        throw new Error(payload.detail || payload.message || `Request failed (${response.status})`);
    }
    return payload;
}

export const getHealth = () => fetch("/api/health").then(parse);
export const listSessions = () => fetch("/api/sessions").then(parse);
export const createSessionRequest = () =>
    fetch("/api/sessions/new", {method: "POST"}).then(parse);
export const getSession = id =>
    fetch(`/api/sessions/${encodeURIComponent(id)}`).then(parse);
export const deleteSessionRequest = id =>
    fetch(`/api/sessions/${encodeURIComponent(id)}`, {method: "DELETE"}).then(parse);
export const getDashboard = id =>
    fetch(`/api/dashboard/${encodeURIComponent(id)}`).then(parse);
export const sendChat = formData =>
    fetch("/api/chat", {method: "POST", body: formData}).then(parse);
export const getKnowledge = () => fetch("/api/knowledge").then(parse);

export function generateDocument(payload) {
    return fetch("/api/documents/generate", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload),
    }).then(parse);
}

export const sessionExportUrl = id =>
    `/api/sessions/${encodeURIComponent(id)}/export`;
