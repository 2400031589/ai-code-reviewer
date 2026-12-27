"""Plain-language explanations and suggested fixes.

Rule-based and deterministic: known messages map to a hint, and anything
else gets a generic hint. AI suggestions are added in Phase 4.
"""

JAVAC_HINTS = [
    ("';' expected",
     "A semicolon is missing at the end of this statement. Add ';' at the end of the line."),
    ("cannot find symbol",
     "The name is misspelled or not declared. Check the spelling, declare the variable or method, or add the missing import."),
    ("incompatible types",
     "The value's type does not match what is expected. Change the declared type, or convert the value explicitly (for example with a cast)."),
    ("missing return statement",
     "Some path through the method ends without returning a value. Add a return statement at the end of the method."),
    ("reached end of file while parsing",
     "A closing brace '}' is missing. Check that every '{' has a matching '}'."),
    ("class, interface, enum, or record expected",
     "There is an extra or misplaced brace. Check that each class and method is closed correctly."),
    ("might not have been initialized",
     "The variable is used before it gets a value. Assign a value when you declare it."),
    ("unreported exception",
     "This method throws a checked exception. Wrap the call in try/catch, or add 'throws' to the method signature."),
    ("unreachable statement",
     "This code can never run. Remove it, or fix the logic before it."),
]

RUFF_HINTS = {
    "F401": "Remove the unused import, or use it in the code.",
    "F811": "This name is defined twice. Rename or remove one of the definitions.",
    "F821": "This name is not defined. Check the spelling, or define or import it before use.",
    "F841": "Remove the unused variable, or use its value.",
    "B006": "Do not use a mutable default argument. Use None as the default and create the list or dict inside the function.",
    "B904": "Re-raise inside except with 'from err' (or 'from None') so the original error is kept.",
    "S105": "A hardcoded password or secret is in the source. Move it to an environment variable or a file outside the code.",
    "S608": "SQL is built by joining text. Use parameterized queries instead.",
    "S603": "A subprocess is started with unchecked input. Pass arguments as a list and validate the input first.",
    "PERF401": "This loop appends to a list one item at a time. A list comprehension is shorter and usually faster.",
    "RET505": "Remove the 'else' after a return, and dedent the code.",
    "SIM108": "This if/else only assigns a value. Use one conditional expression instead.",
}


def suggest_for_javac(message: str, original_line: str) -> tuple[str, str | None]:
    """Return (suggestion, corrected_line). corrected_line is None when no safe fix can be computed."""
    text = message.lower()
    for pattern, hint in JAVAC_HINTS:
        if pattern.lower() in text:
            corrected = (original_line.rstrip() + ";") if pattern == "';' expected" else None
            return hint, corrected
    return "Read the compiler message and fix the code at this line.", None


def suggest_for_ruff(code: str, message: str, fix_message: str | None) -> str:
    if fix_message:
        return fix_message  # Ruff's own suggested fix
    return RUFF_HINTS.get(code, f"Review this line: {message}")


def severity_for_ruff(code: str) -> str:
    if code.startswith("E9"):
        return "Critical"  # syntax errors
    if code.startswith("SIM") or code.startswith("RET"):
        return "Low"
    if code.startswith("S") or code.startswith("F"):
        return "High"
    if code.startswith("B"):
        return "Medium"
    return "Low"


def category_for_ruff(code: str) -> str:
    if code.startswith(("SIM", "RET")):
        return "quality"
    if code.startswith("PERF"):
        return "performance"
    if code.startswith("S"):
        return "security"
    return "bug"