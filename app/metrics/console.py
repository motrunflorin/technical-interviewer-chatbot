"""Readable terminal output for completed turns"""

from __future__ import annotations

from app.metrics.models import TurnMetric


def print_turn(metric: TurnMetric) -> None:
    usage = metric.usage
    separator = "=" * 84
    
    print("\n" + separator)
    print(f"[TURN] {metric.turn_id} | session={metric.session_id[:10]}")
    print(f"[MODEL] {metric.provider}/{metric.model} | fallback={metric.fallback_used}")
    print(
        "[TOKENS] "
        f"input={usage.get('input_tokens', 0)} "
        f"cached={usage.get('cached_input_tokens', 0)} "
        f"output={usage.get('output_tokens', 0)} "
        f"reasoning={usage.get('reasoning_tokens', 0)} "
        f"total={usage.get('total_tokens', 0)}"
    )
    
    print(f"[COST] ${float(usage.get('estimated_cost_usd', 0)):.8f}")
    print(f"[LATENCY] {metric.latency_ms:.0f} ms")
    print("[MODEL RATIONALE]")
    
    for line in metric.model_rationale.splitlines() or ["No rationale returned."]:
        print(f"  {line}")
        
    print("[PROCESSING TRACE]")
    for item in metric.trace:
        print(f"  -> {item.get('step')}: {item.get('detail')}")
        
    if metric.tools:
        print("[TOOLS]")
        for tool in metric.tools:
            print(
                f"  -> {tool.get('name')} success={tool.get('success')} "
                f"duration={float(tool.get('duration_ms', 0)):.0f} ms "
                f"reason={tool.get('selection_reason')}"
            )
            
    if metric.fallback_reason:
        print(f"[FALLBACK REASON] {metric.fallback_reason}")
        
    if metric.error:
        print(f"[ERROR] {metric.error}")
        
    print(separator + "\n")
