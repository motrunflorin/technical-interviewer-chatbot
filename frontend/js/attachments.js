import {MAX_FILES_PER_TURN} from "./config.js";
import {getElements, formatFileSize} from "./dom.js";
import {state} from "./state.js";
import {showToast} from "./ui.js";

export function initializeAttachments() {
    const e = getElements();
    e.attachButton.addEventListener("click", () => e.fileInput.click());
    e.fileInput.addEventListener("change", () => {
        const files = Array.from(e.fileInput.files || []);
        const room = MAX_FILES_PER_TURN - state.selectedFiles.length;
        if (room <= 0) return showToast("Maximum file count reached.", true);
        state.selectedFiles.push(...files.slice(0, room));
        e.fileInput.value = "";
        renderAttachments();
    });
}

export function takeSelectedFiles() {
    const files = [...state.selectedFiles];
    state.selectedFiles = [];
    renderAttachments();
    return files;
}

function renderAttachments() {
    const e = getElements();
    e.attachmentList.innerHTML = "";
    e.attachmentList.classList.toggle("hidden", !state.selectedFiles.length);

    state.selectedFiles.forEach((file, index) => {
        const chip = document.createElement("div");
        chip.className = "attachment-chip";
        chip.innerHTML = `<span>${file.name} · ${formatFileSize(file.size)}</span><button type="button">×</button>`;
        chip.querySelector("button").onclick = () => {
            state.selectedFiles.splice(index, 1);
            renderAttachments();
        };
        e.attachmentList.appendChild(chip);
    });
}
