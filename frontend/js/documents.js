import {generateDocument, sessionExportUrl} from "./api.js";
import {getElements} from "./dom.js";
import {state} from "./state.js";
import {showToast} from "./ui.js";

export function initializeDocuments() {
    const e = getElements();
    e.exportJsonButton.onclick = () => {
        if (state.sessionId) window.location.href = sessionExportUrl(state.sessionId);
    };
    e.exportDocxButton.onclick = () => exportReport("docx");
    e.exportPdfButton.onclick = () => exportReport("pdf");
}

async function exportReport(type) {
    if (!state.sessionId) return;

    try {
        const result = await generateDocument({
            session_id: state.sessionId,
            title: "Sir Askalott Session Report",
            document_type: type,
            source: "session",
            message_id: null,
        });
        window.location.href = result.download_url;
        showToast(`${type.toUpperCase()} session report generated.`);
    } catch (error) {
        showToast(error.message, true);
    }
}
