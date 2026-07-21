import {SESSION_STORAGE_KEY} from "./config.js";

export const state = {
    sessionId: localStorage.getItem(SESSION_STORAGE_KEY) || "",
    sessions: [],
    selectedFiles: [],
    requestInProgress: false,
    sessionLoadVersion: 0,
};

export function rememberSession(sessionId) {
    state.sessionId = sessionId || "";
    if (state.sessionId) {
        localStorage.setItem(SESSION_STORAGE_KEY, state.sessionId);
    } else {
        localStorage.removeItem(SESSION_STORAGE_KEY);
    }
}
