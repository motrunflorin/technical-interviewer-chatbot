import {getHealth} from "./api.js";
import {initializeChat} from "./chat.js";
import {initializeDocuments} from "./documents.js";
import {getElements} from "./dom.js";
import {closeKnowledge, initializeKnowledge} from "./knowledge.js";
import {initializeSessions, startNewSession} from "./sessions.js";
import {initializeKeyboardShortcuts, loadPartials, showToast} from "./ui.js";

async function initialize() {
    try {
        await loadPartials();
        getElements();
        initializeChat();
        initializeDocuments();
        initializeKnowledge();
        initializeKeyboardShortcuts(startNewSession, closeKnowledge);
        await getHealth();
        await initializeSessions();
        getElements().messageInput.focus();
    } catch (error) {
        console.error(error);
        showToast(error.message || "Frontend initialization failed.", true);
    }
}

document.addEventListener("DOMContentLoaded", initialize);
