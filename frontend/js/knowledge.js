import {getKnowledge} from "./api.js";
import {getElements} from "./dom.js";
import {showToast} from "./ui.js";

export function initializeKnowledge() {
    const e = getElements();
    e.knowledgeButton.onclick = showKnowledge;
    e.closeKnowledgeButton.onclick = closeKnowledge;
}

export async function showKnowledge() {
    try {
        const data = await getKnowledge();
        const e = getElements();
        e.knowledgeStats.textContent =
            `${data.stats?.documents || 0} documents · ${data.stats?.indexed_chunks || 0} chunks`;
        e.knowledgeColumns.innerHTML = "";

        Object.entries(data.registries || {}).forEach(([category, entries]) => {
            const section = document.createElement("section");
            section.innerHTML = `<h3>${category}</h3>`;
            entries.forEach(entry => {
                const item = document.createElement("div");
                item.className = "knowledge-item";
                item.textContent = `${entry.id} · ${entry.always_load ? "always" : "retrieval"}`;
                section.appendChild(item);
            });
            e.knowledgeColumns.appendChild(section);
        });

        e.knowledgeModal.classList.remove("hidden");
    } catch (error) {
        showToast(error.message, true);
    }
}

export function closeKnowledge() {
    document.getElementById("knowledgeModal")?.classList.add("hidden");
}
