import {getDashboard} from "./api.js";
import {
    escapeHtml,
    formatNumber,
    getElements,
} from "./dom.js";
import {state} from "./state.js";


export function applyDashboard(data) {
    const elements = getElements();
    const summary = data.summary || {};
    const turns = Array.isArray(data.turns)
        ? data.turns
        : [];

    elements.metricTurns.textContent =
        formatNumber(summary.turns || 0);

    elements.metricTokens.textContent =
        formatNumber(summary.total_tokens || 0);

    elements.metricInput.textContent =
        formatNumber(summary.input_tokens || 0);

    elements.metricOutput.textContent =
        formatNumber(summary.output_tokens || 0);

    elements.metricCost.textContent =
        formatCost(summary.estimated_cost_usd);

    elements.metricLatency.textContent =
        formatLatency(summary.average_latency_ms);

    renderMemoryLabel(data.memory || {});
    renderCurrentPipeline(turns[0] || null);
    renderRecentTurns(turns);
}


export async function refreshDashboard() {
    if (!state.sessionId) {
        resetDashboard();
        return;
    }

    try {
        const data = await getDashboard(state.sessionId);
        applyDashboard(data);
    } catch (error) {
        console.error("Dashboard refresh failed", error);
    }
}


export function resetDashboard() {
    const elements = getElements();

    elements.metricTurns.textContent = "0";
    elements.metricTokens.textContent = "0";
    elements.metricInput.textContent = "0";
    elements.metricOutput.textContent = "0";
    elements.metricCost.textContent = "$0.000000";
    elements.metricLatency.textContent = "0.00 s";

    elements.memoryLabel.textContent =
        "Cross-session memory: 0 saved";

    elements.traceList.innerHTML = `
        <p class="empty-text">
            No processing steps yet.
        </p>
    `;

    elements.recentTurns.innerHTML = `
        <p class="empty-text">
            No turns recorded.
        </p>
    `;
}


function renderMemoryLabel(memory) {
    const elements = getElements();

    const stored = firstNumber(
        memory.stored_sessions,
        memory.session_count,
        memory.count,
    );

    const summarized = firstNumber(
        memory.summarized_sessions,
        memory.summary_count,
    );

    const parts = [
        `${formatNumber(stored)} saved`,
    ];

    if (summarized > 0) {
        parts.push(`${formatNumber(summarized)} summarized`);
    }

    elements.memoryLabel.textContent =
        `Cross-session memory: ${parts.join(" · ")}`;
}


function renderCurrentPipeline(turn) {
    const elements = getElements();
    const trace = Array.isArray(turn?.trace)
        ? turn.trace
        : [];

    elements.traceList.innerHTML = "";

    if (!trace.length) {
        elements.traceList.innerHTML = `
            <p class="empty-text">
                No processing steps yet.
            </p>
        `;
        return;
    }

    trace.forEach(event => {
        const row = document.createElement("div");
        row.className = "trace-item";

        row.innerHTML = `
            <strong>
                ${escapeHtml(
                    event.step
                    || event.event_type
                    || "step",
                )}
            </strong>

            <span>
                ${escapeHtml(
                    event.detail
                    || event.message
                    || "",
                )}
            </span>
        `;

        elements.traceList.appendChild(row);
    });
}


function renderRecentTurns(turns) {
    const elements = getElements();

    elements.recentTurns.innerHTML = "";

    if (!turns.length) {
        elements.recentTurns.innerHTML = `
            <p class="empty-text">
                No turns recorded.
            </p>
        `;
        return;
    }

    turns.slice(0, 8).forEach((turn, index) => {
        elements.recentTurns.appendChild(
            createRecentTurn(turn, index),
        );
    });
}


function createRecentTurn(turn, index) {
    const usage = turn.usage || {};
    const tools = normalizeTools(turn.tools);
    const retrieval = normalizeRetrieval(turn.retrieval);
    const embedding = turn.embedding || {};

    const totalTokens = firstNumber(
        usage.total_tokens,
        turn.total_tokens,
        firstNumber(
            usage.input_tokens,
            turn.input_tokens,
        )
        + firstNumber(
            usage.output_tokens,
            turn.output_tokens,
        ),
    );

    const inputTokens = firstNumber(
        usage.input_tokens,
        turn.input_tokens,
    );

    const outputTokens = firstNumber(
        usage.output_tokens,
        turn.output_tokens,
    );

    const cachedTokens = firstNumber(
        usage.cached_input_tokens,
        turn.cached_input_tokens,
    );

    const cost = firstNumber(
        usage.estimated_cost_usd,
        turn.estimated_cost_usd,
        turn.cost,
    );

    const memoryCount = firstNumber(
        turn.memory_count,
        turn.memories_used,
    );

    const chunkCount = retrieval.length;

    const provider = String(
        turn.provider
        || "unknown",
    );

    const model = String(
        turn.model
        || "unknown",
    );

    const rationale = String(
        turn.model_rationale
        || turn.rationale
        || "No reasoning summary was returned.",
    );

    const question = String(
        turn.question
        || `Turn ${index + 1}`,
    );

    const article = document.createElement("article");
    article.className = "recent-turn";

    article.innerHTML = `
        <div class="recent-header">
            <strong title="${escapeHtml(question)}">
                ${escapeHtml(question)}
            </strong>

            <span>
                ${formatLatency(turn.latency_ms)}
            </span>
        </div>

        <div class="token-row">
            <span>In ${formatNumber(inputTokens)}</span>
            <span>Out ${formatNumber(outputTokens)}</span>
            <span>Total ${formatNumber(totalTokens)}</span>
            ${
                cachedTokens > 0
                    ? `<span>Cached ${formatNumber(cachedTokens)}</span>`
                    : ""
            }
            <span>${formatCost(cost)}</span>
        </div>

        <div class="turn-summary-grid">
            <div class="turn-summary-item">
                <span>Tools</span>
                <strong>
                    ${escapeHtml(
                        tools.length
                            ? tools
                                .map(tool => tool.name)
                                .join(", ")
                            : "none",
                    )}
                </strong>
            </div>

            <div class="turn-summary-item">
                <span>Chunks</span>
                <strong>${formatNumber(chunkCount)}</strong>
            </div>

            <div class="turn-summary-item">
                <span>Memory</span>
                <strong>${formatNumber(memoryCount)}</strong>
            </div>

            <div class="turn-summary-item">
                <span>Embedding</span>
                <strong>
                    ${escapeHtml(
                        formatEmbedding(embedding),
                    )}
                </strong>
            </div>
        </div>

        ${renderToolDetails(tools)}

        ${renderRetrievalDetails(retrieval)}

        <details class="turn-details reasoning-details">
            <summary>Reasoning summary</summary>
            <p>${escapeHtml(rationale)}</p>
        </details>

        <div class="recent-footer">
            <span>${escapeHtml(provider)} / ${escapeHtml(model)}</span>

            ${
                turn.fallback_used
                    ? `
                        <span class="fallback-badge">
                            fallback used
                        </span>
                    `
                    : ""
            }
        </div>
    `;

    return article;
}


function renderToolDetails(tools) {
    if (!tools.length) {
        return "";
    }

    const rows = tools.map(tool => `
        <div class="tool-detail-row">
            <div>
                <strong>${escapeHtml(tool.name)}</strong>
                <span>
                    ${escapeHtml(
                        tool.selectionReason
                        || "Selected for this turn.",
                    )}
                </span>
            </div>

            <small class="${
                tool.success
                    ? "status-success"
                    : "status-error"
            }">
                ${
                    tool.success
                        ? "success"
                        : "failed"
                }
                ·
                ${formatMilliseconds(tool.durationMs)}
            </small>
        </div>
    `).join("");

    return `
        <details class="turn-details">
            <summary>
                Tool details (${tools.length})
            </summary>

            <div class="tool-detail-list">
                ${rows}
            </div>
        </details>
    `;
}


function renderRetrievalDetails(retrieval) {
    if (!retrieval.length) {
        return "";
    }

    const rows = retrieval.slice(0, 5).map((hit, index) => `
        <div class="retrieval-detail-row">
            <div>
                <strong>
                    ${index + 1}.
                    ${escapeHtml(
                        hit.documentId
                        || "knowledge",
                    )}
                </strong>

                <span>
                    ${escapeHtml(hit.category || "")}
                </span>
            </div>

            <small>
                ${formatScore(hit.score)}
            </small>
        </div>
    `).join("");

    return `
        <details class="turn-details">
            <summary>
                Retrieved chunks (${retrieval.length})
            </summary>

            <div class="retrieval-detail-list">
                ${rows}
            </div>
        </details>
    `;
}


function normalizeTools(value) {
    if (!Array.isArray(value)) {
        return [];
    }

    return value.map(tool => {
        if (typeof tool === "string") {
            return {
                name: tool,
                success: true,
                durationMs: 0,
                selectionReason: "",
            };
        }

        return {
            name: String(
                tool.name
                || tool.tool_name
                || "unknown",
            ),
            success: (
                tool.success !== false
                && !tool.error
            ),
            durationMs: firstNumber(
                tool.duration_ms,
                tool.latency_ms,
            ),
            selectionReason: String(
                tool.selection_reason
                || tool.reason
                || "",
            ),
        };
    });
}


function normalizeRetrieval(value) {
    if (!Array.isArray(value)) {
        return [];
    }

    return value.map(hit => ({
        documentId: String(
            hit.document_id
            || hit.source
            || hit.id
            || "",
        ),
        category: String(
            hit.category
            || hit.document_category
            || "",
        ),
        score: Number(
            hit.score
            ?? hit.similarity
            ?? 0,
        ),
    }));
}


function formatEmbedding(embedding) {
    const provider = String(
        embedding.provider
        || "unknown",
    );

    const model = String(
        embedding.model
        || "unknown",
    );

    const cacheHit = Boolean(
        embedding.query_cache_hit
        ?? embedding.cache_hit
        ?? false,
    );

    return `${provider}/${model} · cache ${
        cacheHit ? "hit" : "miss"
    }`;
}


function formatLatency(milliseconds) {
    return `${
        (
            Number(milliseconds || 0)
            / 1000
        ).toFixed(2)
    } s`;
}


function formatMilliseconds(milliseconds) {
    const value = Number(milliseconds || 0);

    if (value >= 1000) {
        return `${(value / 1000).toFixed(2)} s`;
    }

    return `${Math.round(value)} ms`;
}


function formatCost(value) {
    return `$${Number(value || 0).toFixed(6)}`;
}


function formatScore(value) {
    const number = Number(value || 0);

    if (number <= 1) {
        return number.toFixed(3);
    }

    return number.toFixed(2);
}


function firstNumber(...values) {
    for (const value of values) {
        const parsed = Number(value);

        if (Number.isFinite(parsed)) {
            return parsed;
        }
    }

    return 0;
}