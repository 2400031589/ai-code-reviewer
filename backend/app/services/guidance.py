from app.schemas import Guide

# Order matters for javac: more specific messages must come before general ones.
JAVA_RULES: list[dict] = [
    {
        "match": "';' expected",
        "concept": "Every statement must end with a semicolon",
        "why": "Java reads code as a list of statements. A semicolon marks where one statement stops. Without it, the compiler cannot tell where this line ends.",
        "fix": [
            "Go to the line shown in the report.",
            "Add a semicolon (;) at the very end of that line.",
            "Compile again. Fix the next error if there is one.",
        ],
        "avoid": "Check that every line that does a job (assignments, return, method calls) ends with ;. Lines that open or close a block end with { or } instead.",
        "bad": "return a + b",
        "good": "return a + b;",
    },
    {
        "match": "should be declared in a file named",
        "concept": "A public class must be saved in a file with the same name",
        "why": "Java requires a public class to live in a file whose name matches the class name exactly, including capital letters.",
        "fix": [
            "Read the class name in the message, for example Calculator.",
            "Rename the file to Calculator.java, using the same capitals.",
            "Or rename the class so it matches the file name.",
            "Compile again.",
        ],
        "avoid": "When you copy code from a website, look at the 'public class' line first and name your file to match it.",
        "bad": "// file: calc.java\npublic class Calculator {\n}",
        "good": "// file: Calculator.java\npublic class Calculator {\n}",
    },
    {
        "match": "cannot find symbol",
        "concept": "A name must be declared before you use it",
        "why": "Java only knows the names you declared: variables, methods, and classes. A misspelled name, a missing declaration, or a class that was not imported is unknown to the compiler. Java is case-sensitive, so Total and total are different names.",
        "fix": [
            "Check the spelling and capital letters of the name on this line.",
            "If it is a variable, declare it with a type first, for example: int total = 0;",
            "If it is a class such as ArrayList or Scanner, add an import at the top, for example: import java.util.ArrayList;",
            "If it is a method, check that the method exists in the class you are calling.",
        ],
        "avoid": "Declare a variable on the line where you first need it. Use your editor's autocomplete to avoid typos.",
        "bad": "System.out.println(total);",
        "good": "int total = 0;\nSystem.out.println(total);",
    },
    {
        "match": "possible lossy conversion",
        "concept": "Some numbers cannot be stored in a smaller type without a cast",
        "why": "A double can hold decimals such as 3.7, but an int cannot. Java refuses to silently throw away the decimal part, so it asks you to say so explicitly.",
        "fix": [
            "If you need the decimals, change the variable's type to double.",
            "If you want only the whole part, add a cast such as (int) before the value.",
        ],
        "avoid": "Pick the variable type that matches the kind of number you store.",
        "bad": "int x = 3.7;",
        "good": "double x = 3.7;\n// or: int x = (int) 3.7;",
    },
    {
        "match": "incompatible types",
        "concept": "A value must match the type of the variable that stores it",
        "why": "Java checks types before the program runs. A number cannot be stored in a text variable, and text cannot be stored in a number variable, unless you convert it.",
        "fix": [
            "Look at the type on the left side (String, int, List<...>) and the value on the right.",
            "Convert the value so its type matches, for example String.valueOf(5) turns the number 5 into text.",
            "Or change the variable's declared type to match the value.",
        ],
        "avoid": "Write the type you expect next to each variable. If the type on the left and right differ, fix that before you run the program.",
        "bad": "String s = 5;",
        "good": "String s = String.valueOf(5);",
    },
    {
        "match": "missing return statement",
        "concept": "Every path through a method must return a value",
        "why": "The method promises to return a value, but one path (for example, no if condition was true) reaches the end without returning anything.",
        "fix": [
            "Find the branch that does not return.",
            "Add an else branch that returns, or add a return at the end of the method.",
        ],
        "avoid": "When a method returns a value, check every if/else branch and make sure each one ends with a return.",
        "bad": "if (x > 0) {\n    return 1;\n}",
        "good": "if (x > 0) {\n    return 1;\n}\nreturn 0;",
    },
    {
        "match": "might not have been initialized",
        "concept": "A variable needs a starting value before it is used",
        "why": "You used the variable before giving it a value. Its value would be unknown, so Java stops you.",
        "fix": [
            "Give the variable a starting value where you declare it.",
            "For a running total, start with 0.",
        ],
        "avoid": "Declare and assign in one line whenever you can, for example int total = 0;",
        "bad": "int total;\ntotal += 5;",
        "good": "int total = 0;\ntotal += 5;",
    },
    {
        "match": "unreported exception",
        "concept": "Some exceptions must be handled or declared",
        "why": "Methods like file reading can fail with checked exceptions such as IOException. Java requires you either to catch the exception or to declare that the method throws it.",
        "fix": [
            "Option A: wrap the risky code in try { ... } catch (IOException e) { ... }.",
            "Option B: add 'throws IOException' to the method signature so the caller must handle it.",
        ],
        "avoid": "When a method can fail (files, network, input), read its documentation and handle the exception on purpose.",
        "bad": "public static void f() {\n    throw new java.io.IOException(\"x\");\n}",
        "good": "public static void f() throws java.io.IOException {\n    throw new java.io.IOException(\"x\");\n}",
    },
    {
        "match": "unreachable statement",
        "concept": "Code after return (or break, throw) never runs",
        "why": "A return leaves the method immediately, so the lines after it can never execute. Java reports this because it is almost always a mistake.",
        "fix": [
            "Move the line above the return, or delete it if it is not needed.",
        ],
        "avoid": "Put return as the last line of a method or block.",
        "bad": "return 0;\nSystem.out.println(\"done\");",
        "good": "System.out.println(\"done\");\nreturn 0;",
    },
    {
        "match": "reached end of file while parsing",
        "concept": "Every opening brace needs a closing brace",
        "why": "Each { opens a block (class, method, if, loop) and each } closes it. The file ended while a block was still open, so a } is missing.",
        "fix": [
            "Count the { and } characters in the file.",
            "Add the missing } at the end of the block that is not closed.",
            "Use your editor's bracket matching (click next to a brace) to find the pair.",
        ],
        "avoid": "Write the closing } as soon as you type the opening {, then fill the body in between.",
        "bad": "public class Demo {\n    public static void main(String[] args) {\n    }",
        "good": "public class Demo {\n    public static void main(String[] args) {\n    }\n}",
    },
    {
        "match": "class, interface, enum, or record expected",
        "concept": "An extra closing brace ends the class too early",
        "why": "Java expects only class-level code at this point. A } above this line closed the class or method early, so the following code is outside any class.",
        "fix": [
            "Look at the line just above the message for an extra }.",
            "Remove the extra brace, or move it so each method is closed exactly once.",
        ],
        "avoid": "Indent your code consistently. Misplaced braces become visible when the indentation looks wrong.",
        "bad": "public class Demo {\n}\n}",
        "good": "public class Demo {\n}",
    },
    {
        "match": "non-static",
        "concept": "Static and instance members are different",
        "why": "main and other static methods belong to the class itself and cannot use instance methods or variables directly. An instance member needs an object first.",
        "fix": [
            "Option A: make the method static, for example: static void greet() { ... }",
            "Option B: create an object and call the method on it: Demo d = new Demo(); d.greet();",
        ],
        "avoid": "Use static for helper methods called from main. Use objects when each object has its own data.",
        "bad": "void greet() { }\n// inside main: greet();",
        "good": "static void greet() { }\n// inside main: greet();",
    },
    {
        "match": "cannot be applied to given types",
        "concept": "Arguments must match the method's parameters",
        "why": "You called a method with the wrong number or type of values. The method expects a specific list of inputs.",
        "fix": [
            "Find the method declaration and read its parameters.",
            "Pass the same number of values, in the same order, with matching types.",
        ],
        "avoid": "Hover over a method name in your editor to see its parameters before you call it.",
        "bad": "add(1)   // method is add(int a, int b)",
        "good": "add(1, 2)",
    },
    {
        "match": "[rawtypes]",
        "concept": "Generic types need a type inside < >",
        "why": "A List without a type can hold anything, so Java cannot check what you store. It is a warning, not an error, but it hides mistakes.",
        "fix": [
            "Add the type inside < >, for example List<String>.",
        ],
        "avoid": "Always write the type when you create a generic collection.",
        "bad": "List names = new ArrayList();",
        "good": "List<String> names = new ArrayList<>();",
    },
    {
        "match": "[removal]",
        "concept": "Some old methods were removed from Java",
        "why": "This method is marked for removal and may stop working in future Java versions.",
        "fix": [
            "Replace it with the newer method shown in the example.",
        ],
        "avoid": "Read warnings. They often point to a newer, safer way of doing the same job.",
        "bad": "Integer boxed = new Integer(5);",
        "good": "Integer boxed = Integer.valueOf(5);",
    },
]

RUFF_RULES: dict[str, dict] = {
    "F401": {
        "concept": "Unused imports",
        "why": "You imported a module that the code never uses. It does no harm when it runs, but it makes the file harder to read and can hide real problems.",
        "fix": ["Delete the import line.", "Run the program again to confirm nothing breaks."],
        "avoid": "Let your editor remove unused imports automatically when you save.",
        "bad": "import os\n\nprint('hi')",
        "good": "print('hi')",
    },
    "F841": {
        "concept": "Unused variables",
        "why": "You stored a value in a variable and never read it. Either the code that uses it is missing, or the variable is not needed.",
        "fix": ["Use the variable where it was meant to be used.", "Or delete the assignment if it is not needed."],
        "avoid": "Name variables for what they hold, and check that each one is read at least once.",
        "bad": "temp = 42\nreturn 'done'",
        "good": "return 'done'",
    },
    "F821": {
        "concept": "Name is not defined",
        "why": "Python cannot find a variable, function, or import with this name. This is usually a typo or a variable used before it was created.",
        "fix": ["Check the spelling and capital letters.", "Create the variable before the line that uses it.", "Import the module if it comes from a library."],
        "avoid": "Give variables clear names and use autocomplete to avoid typos.",
        "bad": "print(totl)",
        "good": "total = 0\nprint(total)",
    },
    "B006": {
        "concept": "Mutable default arguments are shared between calls",
        "why": "A default value like [] is created once, when the function is defined. Every call that uses the default gets the same list, so items from earlier calls remain.",
        "fix": ["Use None as the default.", "Create the list inside the function when the argument is None."],
        "avoid": "Never use [], {} or other mutable objects as default arguments.",
        "bad": "def add_item(item, items=[]):\n    items.append(item)\n    return items",
        "good": "def add_item(item, items=None):\n    if items is None:\n        items = []\n    items.append(item)\n    return items",
    },
    "B904": {
        "concept": "Re-raising an error inside except loses the original cause",
        "why": "Raising a new error inside an except block without 'from' hides where the first error came from.",
        "fix": ["Add 'from err' (or 'from None' if you intend to hide it) to the raise line."],
        "avoid": "Use 'raise NewError(...) from err' whenever you convert one error into another.",
        "bad": "except ValueError as err:\n    raise RuntimeError('bad input')",
        "good": "except ValueError as err:\n    raise RuntimeError('bad input') from err",
    },
    "S105": {
        "concept": "Never store passwords or keys in source code",
        "why": "Anyone who can read the file, including people you share it with or who see it online, can read the secret. Copies of the code are hard to recall once shared.",
        "fix": ["Move the value to an environment variable or a config file kept out of the project.", "Rotate (change) the secret if it was already shared."],
        "avoid": "Keep secrets in a .env file that is listed in .gitignore and never committed.",
        "bad": "API_KEY = 'sk-123456'",
        "good": "import os\nAPI_KEY = os.environ['API_KEY']",
    },
    "S608": {
        "concept": "Building SQL by joining text lets attackers change the query",
        "why": "If user input is glued into an SQL string, input such as ' OR '1'='1 changes what the database runs. This is called SQL injection.",
        "fix": ["Use a parameterized query: put ? in the SQL and pass the values separately."],
        "avoid": "Never build SQL with + or f-strings. Always pass values as parameters.",
        "bad": "query = \"SELECT * FROM users WHERE name = '\" + name + \"'\"",
        "good": "cursor.execute(\"SELECT * FROM users WHERE name = ?\", (name,))",
    },
    "PERF401": {
        "concept": "A list comprehension is shorter and faster than a loop with append",
        "why": "The loop builds a list one item at a time. A comprehension does the same job in one expression.",
        "fix": ["Replace the loop and append with a list comprehension."],
        "avoid": "When a loop only builds a list, try a comprehension first.",
        "bad": "result = []\nfor v in values:\n    result.append(v * 2)",
        "good": "result = [v * 2 for v in values]",
    },
    "RET505": {
        "concept": "An else after return is not needed",
        "why": "When the if branch returns, the code after it only runs if the if did not return. The else adds nothing.",
        "fix": ["Remove the else and dedent its code."],
        "avoid": "Return early for special cases, then write the normal case without else.",
        "bad": "if x > 0:\n    return 'positive'\nelse:\n    return 'not positive'",
        "good": "if x > 0:\n    return 'positive'\nreturn 'not positive'",
    },
    "SIM108": {
        "concept": "A simple if/else that only assigns can be one line",
        "why": "Both branches assign the same variable, so a conditional expression says the same thing more briefly.",
        "fix": ["Replace the if/else with a conditional expression."],
        "avoid": "Use a conditional expression for simple value choices.",
        "bad": "if ok:\n    label = 'yes'\nelse:\n    label = 'no'",
        "good": "label = 'yes' if ok else 'no'",
    },
}

RUFF_SYNTAX = {
    "concept": "Python syntax error: the code is not valid Python",
    "why": "Python could not read this line. Usually a colon, bracket, or quote is missing, or a line is indented wrongly.",
    "fix": [
        "Read the line number and the position marker in the message.",
        "Check that def, if, for, while, class lines end with a colon (:).",
        "Check that every ( [ { and quote has a matching closing one.",
        "Fix errors from the top: one missing bracket can cause an error on a later line.",
    ],
    "avoid": "Turn on your editor's Python linting so syntax errors show up while you type.",
    "bad": "def add(a, b)\n    return a + b",
    "good": "def add(a, b):\n    return a + b",
}

FALLBACK_JAVA = {
    "concept": "Read the compiler message carefully",
    "why": "The compiler found something it cannot accept at this point in the code.",
    "fix": [
        "Read the exact message and go to the line number shown.",
        "Fix the first error from the top. One error can cause others below it.",
        "Compile again after each fix.",
    ],
    "avoid": "Compile often, after every few lines, so each error is small and easy to find.",
    "bad": None,
    "good": None,
}

FALLBACK_PYTHON = {
    "concept": "Read the rule message carefully",
    "why": "The linter found a pattern that is usually a mistake or can be written more clearly.",
    "fix": [
        "Read the message and go to the line number shown.",
        "Decide whether the pattern is really a problem in your program.",
        "Fix it, or leave it if it is intended, then run the code again.",
    ],
    "avoid": "Run a linter while you write so these show up early.",
    "bad": None,
    "good": None,
}


def _match_javac(message: str) -> dict | None:
    lowered = message.lower()
    for rule in JAVA_RULES:
        if rule["match"].lower() in lowered:
            return rule
    return None


def _match_ruff(code: str) -> dict | None:
    if code.startswith("E9"):
        return RUFF_SYNTAX
    return RUFF_RULES.get(code)


def guide_for(source: str, code: str, title: str, original: str, line: int) -> Guide:
    shown = original.strip() or "(empty line)"

    if source == "javac":
        rule = _match_javac(title) or FALLBACK_JAVA
        what = f'The compiler said: "{title}". Line {line} contains: {shown}. {rule["why"]}'
    else:
        rule = _match_ruff(code) or FALLBACK_PYTHON
        what = f"Line {line} contains: {shown}. {rule['why']}"

    return Guide(
        concept=rule["concept"],
        what_happened=what,
        how_to_fix=list(rule["fix"]),
        how_to_avoid=rule["avoid"],
        example_bad=rule.get("bad"),
        example_good=rule.get("good"),
    )