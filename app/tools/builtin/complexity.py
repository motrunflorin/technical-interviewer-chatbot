"""Metrics used during code-complexity discussion"""

from __future__ import annotations

import ast
from typing import Any

from app.tools.base import Tool, ToolContext


DECISION_NODES = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.Try,
    ast.IfExp,
    ast.BoolOp,
    ast.comprehension,
    ast.Match,
)


class ComplexityVisitor(ast.NodeVisitor):
    """Collect complexity signals"""

    def __init__(self) -> None:
        self.current_depth = 0
        self.max_depth = 0
        self.decision_points = 0
        self.loops = 0
        self.exception_handlers = 0

    def generic_visit(self, node: ast.AST) -> None:
        increases_depth = isinstance(
            node,
            (
                ast.If,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.Try,
                ast.With,
                ast.AsyncWith,
                ast.Match,
            ),
        )

        if isinstance(node, DECISION_NODES):
            if isinstance(node, ast.BoolOp):
                self.decision_points += max(1, len(node.values) - 1)
            elif isinstance(node, ast.Try):
                self.decision_points += (
                    len(node.handlers)
                    + int(bool(node.orelse))
                    + int(bool(node.finalbody))
                )
            elif isinstance(node, ast.Match):
                self.decision_points += len(node.cases)
            else:
                self.decision_points += 1

        if isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
            self.loops += 1

        if isinstance(node, ast.ExceptHandler):
            self.exception_handlers += 1

        if increases_depth:
            self.current_depth += 1
            self.max_depth = max(self.max_depth, self.current_depth)

        super().generic_visit(node)

        if increases_depth:
            self.current_depth -= 1


def _function_metrics(
    function: ast.FunctionDef | ast.AsyncFunctionDef,
) -> dict[str, Any]:
    visitor = ComplexityVisitor()
    visitor.visit(function)
    end_line = getattr(function, "end_lineno", function.lineno) or function.lineno

    return {
        "name": function.name,
        "line": function.lineno,
        "lines": end_line - function.lineno + 1,
        "decision_points": visitor.decision_points,
        "approximate_cyclomatic_complexity": 1 + visitor.decision_points,
        "loops": visitor.loops,
        "maximum_nesting": visitor.max_depth,
        "is_async": isinstance(function, ast.AsyncFunctionDef),
    }


def analyze_complexity(context: ToolContext) -> dict[str, Any]:
    """Return  metrics without making the final quality judgment"""

    code_file = next(
        (
            item
            for item in context.files
            if item.stored.extension == ".py" and (item.content or "").strip()
        ),
        None,
    )
    
    source = code_file.content if code_file is not None else context.message

    if not source.strip():
        return {"success": False, "error": "No Python code was provided."}

    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return {
            "success": False,
            "error": f"Python syntax error on line {error.lineno}: {error.msg}",
        }

    functions = [
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    
    module_visitor = ComplexityVisitor()
    module_visitor.visit(tree)

    return {
        "success": True,
        "task": "analyze_python_complexity",
        "source_name": (
            code_file.stored.original_name
            if code_file is not None
            else "pasted_code.py"
        ),
        "module_metrics": {
            "lines": len(source.splitlines()),
            "functions": len(functions),
            "classes": sum(
                isinstance(node, ast.ClassDef) for node in ast.walk(tree)
            ),
            "decision_points": module_visitor.decision_points,
            "approximate_cyclomatic_complexity": (
                1 + module_visitor.decision_points
            ),
            "loops": module_visitor.loops,
            "exception_handlers": module_visitor.exception_handlers,
            "maximum_nesting": module_visitor.max_depth,
        },
        "functions": [_function_metrics(function) for function in functions],
        "method_note": (
            "Metrics are AST-based approximations and are not a replacement "
            "for a full static-analysis suite."
        ),
    }


complexity_tool = Tool(
    name="complexity_analyzer",
    description=(
        "Measure Python decision points, loops, nesting, and approximate "
        "cyclomatic complexity."
    ),
    callback=analyze_complexity,
    knowledge_procedures=("code_complexity_analysis",),
)