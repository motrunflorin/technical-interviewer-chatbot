let cache = null;

export function getElements() {
    if (cache) return cache;
    const ids = [
        "newSessionButton","sessionSelect","sessionList","sessionLabel","memoryLabel",
        "metricTurns","metricTokens","metricInput","metricOutput","metricCost","metricLatency",
        "pipelineStatus","traceList","recentTurns","knowledgeButton","exportJsonButton",
        "exportDocxButton","exportPdfButton","deleteSessionButton","chatTitle","messages",
        "chatForm","fileInput","attachButton","messageInput","sendButton","attachmentList",
        "knowledgeModal","closeKnowledgeButton","knowledgeStats","knowledgeColumns",
        "toastContainer"
    ];
    cache = {};
    ids.forEach(id => {
        const element = document.getElementById(id);
        if (!element) throw new Error(`Missing element #${id}`);
        cache[id] = element;
    });
    return cache;
}

export const formatNumber = value => Number(value || 0).toLocaleString();

export function formatFileSize(bytes) {
    const value = Number(bytes || 0);
    if (value < 1024) return `${value} B`;
    if (value < 1024 * 1024) return `${(value / 1024).toFixed(1)} KB`;
    return `${(value / 1024 / 1024).toFixed(1)} MB`;
}

export function escapeHtml(value) {
    const div = document.createElement("div");
    div.textContent = String(value ?? "");
    return div.innerHTML;
}
