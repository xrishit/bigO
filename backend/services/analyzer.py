"""
Static Code Analyzer
====================
AST-based analysis for Python code and regex-based heuristics for Java.
Detects loops, recursion, data structures, and estimates Big-O complexity.
"""
import ast
import re
from typing import Dict, List, Any


# ---------------------------------------------------------------------------
# Python Analyzer (AST-based)
# ---------------------------------------------------------------------------

class PythonComplexityVisitor(ast.NodeVisitor):
    """Walk a Python AST and collect structural metrics."""

    def __init__(self):
        self.max_loop_depth = 0
        self.current_loop_depth = 0
        self.has_recursion = False
        self.function_names: set = set()
        self.called_names: set = set()
        self._current_function_name: str = ""  # tracks which function we're inside
        self.data_structures: List[str] = []
        self.has_sorting = False
        self.has_binary_search_pattern = False
        self.has_dp_pattern = False
        self.has_divide_conquer = False
        self.loop_details: List[dict] = []

    # -- functions ----------------------------------------------------------
    def visit_FunctionDef(self, node: ast.FunctionDef):
        self.function_names.add(node.name)
        prev = self._current_function_name
        self._current_function_name = node.name
        self.generic_visit(node)
        self._current_function_name = prev

    visit_AsyncFunctionDef = visit_FunctionDef

    # -- calls --------------------------------------------------------------
    def visit_Call(self, node: ast.Call):
        if isinstance(node.func, ast.Name):
            name = node.func.id
            self.called_names.add(name)
            # Recursion = calling the same function we're currently inside
            if name == self._current_function_name and name:
                self.has_recursion = True
            if name in ("sorted", "sort"):
                self.has_sorting = True
        elif isinstance(node.func, ast.Attribute):
            attr = node.func.attr
            if attr == "sort":
                self.has_sorting = True
            if attr in ("append", "extend", "add", "pop", "push"):
                self._detect_ds_from_attr(attr)
        self.generic_visit(node)

    # -- loops --------------------------------------------------------------
    def visit_For(self, node: ast.For):
        self._enter_loop(node)
        self.generic_visit(node)
        self._exit_loop()

    def visit_While(self, node: ast.While):
        self._enter_loop(node)
        # Detect binary-search-like while with mid calculation
        body_src = ast.dump(node)
        if "mid" in body_src or "lo" in body_src or "hi" in body_src:
            self.has_binary_search_pattern = True
        self.generic_visit(node)
        self._exit_loop()

    def _enter_loop(self, node):
        self.current_loop_depth += 1
        self.max_loop_depth = max(self.max_loop_depth, self.current_loop_depth)
        self.loop_details.append({
            "type": type(node).__name__,
            "depth": self.current_loop_depth,
            "line": node.lineno,
        })

    def _exit_loop(self):
        self.current_loop_depth -= 1

    # -- subscripts / data structures ----------------------------------------
    def visit_Subscript(self, node: ast.Subscript):
        self.generic_visit(node)

    def visit_Dict(self, node: ast.Dict):
        if "dict/hashmap" not in self.data_structures:
            self.data_structures.append("dict/hashmap")
        self.generic_visit(node)

    def visit_Set(self, node: ast.Set):
        if "set" not in self.data_structures:
            self.data_structures.append("set")
        self.generic_visit(node)

    def visit_List(self, node: ast.List):
        if "list/array" not in self.data_structures:
            self.data_structures.append("list/array")
        self.generic_visit(node)

    def visit_ListComp(self, node: ast.ListComp):
        if "list comprehension" not in self.data_structures:
            self.data_structures.append("list comprehension")
        # A list comprehension with nested generators adds loop depth
        depth = len(node.generators)
        self.max_loop_depth = max(self.max_loop_depth, depth)
        self.generic_visit(node)

    def _detect_ds_from_attr(self, attr: str):
        if attr in ("append", "extend", "pop") and "list/array" not in self.data_structures:
            self.data_structures.append("list/array")
        if attr == "add" and "set" not in self.data_structures:
            self.data_structures.append("set")

    # -- assignments (DP detection) ------------------------------------------
    def visit_Assign(self, node: ast.Assign):
        # Detect dp[i] = ... pattern
        for target in node.targets:
            if isinstance(target, ast.Subscript):
                if isinstance(target.value, ast.Name):
                    if target.value.id in ("dp", "memo", "cache", "table"):
                        self.has_dp_pattern = True
        self.generic_visit(node)


def _check_recursion(visitor: PythonComplexityVisitor) -> bool:
    """Check if any function calls itself recursively."""
    return visitor.has_recursion


def _estimate_python_complexity(visitor: PythonComplexityVisitor) -> Dict[str, str]:
    """Heuristic Big-O estimation from collected metrics."""
    has_recursion = _check_recursion(visitor)
    depth = visitor.max_loop_depth

    # -- Time Complexity ---------------------------------------------------
    if visitor.has_dp_pattern:
        time_comp = "O(N·M) — Dynamic Programming detected"
    elif visitor.has_binary_search_pattern:
        time_comp = "O(log N) — Binary Search pattern detected"
    elif visitor.has_sorting and depth <= 1:
        time_comp = "O(N log N) — Sorting dominates"
    elif has_recursion and depth == 0:
        time_comp = "O(2^N) — Recursive without memoization (worst case)"
    elif depth == 0:
        time_comp = "O(1) — Constant"
    elif depth == 1:
        time_comp = "O(N) — Single loop"
    elif depth == 2:
        time_comp = "O(N²) — Nested loops (depth 2)"
    elif depth == 3:
        time_comp = "O(N³) — Nested loops (depth 3)"
    else:
        time_comp = f"O(N^{depth}) — Deeply nested loops"

    # Recursion modifier
    if has_recursion and not visitor.has_dp_pattern and depth > 0:
        time_comp += " + recursive calls"

    # -- Space Complexity --------------------------------------------------
    if visitor.has_dp_pattern:
        space_comp = "O(N) — DP table storage"
    elif "dict/hashmap" in visitor.data_structures or "set" in visitor.data_structures:
        space_comp = "O(N) — Hash-based storage"
    elif "list/array" in visitor.data_structures:
        space_comp = "O(N) — Array storage"
    elif has_recursion:
        space_comp = "O(N) — Recursion call stack"
    else:
        space_comp = "O(1) — Constant"

    return {"time": time_comp, "space": space_comp}


def _generate_python_suggestions(visitor: PythonComplexityVisitor) -> List[str]:
    """Produce actionable optimization hints."""
    suggestions = []

    if visitor.max_loop_depth >= 2:
        suggestions.append(
            "🔁 Nested loops detected (depth {depth}). Consider using a HashMap/Set "
            "to reduce inner-loop lookups from O(N) to O(1).".format(depth=visitor.max_loop_depth)
        )

    if _check_recursion(visitor) and not visitor.has_dp_pattern:
        suggestions.append(
            "♻️ Recursion without memoization detected. Add @functools.lru_cache "
            "or build a DP table to avoid recomputing sub-problems."
        )

    if visitor.has_sorting and visitor.max_loop_depth >= 1:
        suggestions.append(
            "📊 Sorting + iteration detected. Verify the sort is necessary — "
            "a single-pass HashMap approach might bring O(N log N) → O(N)."
        )

    if "list/array" in visitor.data_structures and "set" not in visitor.data_structures:
        suggestions.append(
            "💡 Using arrays for lookups? A Set or Dict provides O(1) membership "
            "checks vs O(N) for list scans."
        )

    if visitor.max_loop_depth >= 3:
        suggestions.append(
            "⚠️ Triple-nested (or deeper) loops found. This is O(N³)+ which is "
            "rarely acceptable for N > 100. Look for mathematical shortcuts or "
            "divide-and-conquer strategies."
        )

    if not suggestions:
        suggestions.append("✅ Code looks reasonably optimized. No major red flags detected.")

    return suggestions


def analyze_python(code: str) -> Dict[str, Any]:
    """Full static analysis for Python source code."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {
            "time_complexity": "Error — Syntax Error",
            "space_complexity": "Error",
            "suggestions": [f"❌ Syntax error at line {e.lineno}: {e.msg}"],
            "detected_structures": [],
            "loop_details": [],
            "has_recursion": False,
        }

    visitor = PythonComplexityVisitor()
    visitor.visit(tree)
    has_recursion = _check_recursion(visitor)
    complexity = _estimate_python_complexity(visitor)
    suggestions = _generate_python_suggestions(visitor)

    return {
        "time_complexity": complexity["time"],
        "space_complexity": complexity["space"],
        "suggestions": suggestions,
        "detected_structures": visitor.data_structures,
        "loop_details": visitor.loop_details,
        "has_recursion": has_recursion,
    }


# ---------------------------------------------------------------------------
# Java Analyzer (Regex / heuristic based)
# ---------------------------------------------------------------------------

def analyze_java(code: str) -> Dict[str, Any]:
    """Heuristic analysis for Java source code."""
    loop_pattern = re.compile(r'\b(for|while)\s*\(')
    recursion_pattern = re.compile(r'(\w+)\s*\([^)]*\)\s*\{[^}]*\1\s*\(', re.DOTALL)

    loops = loop_pattern.findall(code)
    loop_count = len(loops)

    # Try to detect nesting by indentation / brace depth
    max_depth = 0
    current_depth = 0
    in_loop = False
    for line in code.split('\n'):
        stripped = line.strip()
        if loop_pattern.search(stripped):
            current_depth += 1
            max_depth = max(max_depth, current_depth)
            in_loop = True
        if '}' in stripped and in_loop:
            current_depth = max(0, current_depth - 1)
            if current_depth == 0:
                in_loop = False

    has_recursion = bool(recursion_pattern.search(code))
    has_sorting = bool(re.search(r'Arrays\.sort|Collections\.sort|\.sort\(', code))

    # Data structures
    ds = []
    if re.search(r'HashMap|TreeMap|LinkedHashMap', code):
        ds.append("HashMap")
    if re.search(r'HashSet|TreeSet', code):
        ds.append("HashSet")
    if re.search(r'ArrayList|LinkedList|Vector', code):
        ds.append("List")
    if re.search(r'int\s*\[|String\s*\[|double\s*\[', code):
        ds.append("Array")
    if re.search(r'Stack|Deque|Queue|PriorityQueue', code):
        ds.append("Stack/Queue")

    # Complexity estimation
    if has_sorting and max_depth <= 1:
        time_comp = "O(N log N) — Sorting detected"
    elif has_recursion and max_depth == 0:
        time_comp = "O(2^N) — Recursive (worst case estimate)"
    elif max_depth == 0:
        time_comp = "O(1) — Constant"
    elif max_depth == 1:
        time_comp = "O(N) — Single loop"
    elif max_depth == 2:
        time_comp = "O(N²) — Nested loops"
    else:
        time_comp = f"O(N^{max_depth}) — Deep nesting"

    if has_recursion and max_depth > 0:
        time_comp += " + recursive calls"

    # Space
    if "HashMap" in ds or "HashSet" in ds:
        space_comp = "O(N) — Hash-based storage"
    elif ds:
        space_comp = "O(N) — Collection storage"
    elif has_recursion:
        space_comp = "O(N) — Recursion stack"
    else:
        space_comp = "O(1) — Constant"

    # Suggestions
    suggestions = []
    if max_depth >= 2:
        suggestions.append(
            "🔁 Nested loops detected. Consider using a HashMap for O(1) lookups."
        )
    if has_recursion:
        suggestions.append(
            "♻️ Recursion detected. Consider iterative approach or memoization."
        )
    if not suggestions:
        suggestions.append("✅ Code structure looks reasonable.")

    return {
        "time_complexity": time_comp,
        "space_complexity": space_comp,
        "suggestions": suggestions,
        "detected_structures": ds,
        "loop_details": [{"count": loop_count, "max_depth": max_depth}],
        "has_recursion": has_recursion,
    }


# ---------------------------------------------------------------------------
# Public entry-point
# ---------------------------------------------------------------------------

def analyze_static(code: str, language: str) -> Dict[str, Any]:
    """Dispatch to the appropriate language analyzer."""
    if language == "python":
        return analyze_python(code)
    elif language == "java":
        return analyze_java(code)
    else:
        return {
            "time_complexity": "Unknown — unsupported language",
            "space_complexity": "Unknown",
            "suggestions": ["Language not yet supported for static analysis."],
            "detected_structures": [],
            "loop_details": [],
            "has_recursion": False,
        }
