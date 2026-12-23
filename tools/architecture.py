"""The README's Architecture block (decision 154; P10b's expectation, F): the drawing of the three hooks and the table of the
pieces, read from the kit's source by its syntax tree, never by running it: the hooks (`install.NAMES`), the mode each hook runs
(the map inside `cli.run`), the exit codes (`findings.py`), the count of the rules (`rules.py`, `personal.py`), a search's time
limit (`engine.TIMEOUT`), the package's modules, and the CI's command (`tools/ci.sh`). The words live in the small tables below:
a mode, an exit code or a module with no words, or words for one that is gone, is a problem, never a guess. tools/readme.py
writes the block and checks it."""
import ast
import re
from pathlib import Path

CODES = {"CLEAN": "clean", "BLOCKED": "blocked", "USAGE": "usage error", "REVIEW": "review", "CONFIG": "configuration error"}
READS = {"commit": ("the staged files, paths and contents,", "and who commits"),  # each hook's mode, by what it reads
         "message": ("the message", "and its trailers"),
         "push": ("every commit, file, message,", "tag and name that would leave")}
PIECES = ((("install",), "writes the {hooks} hooks"),
          (("cli", "findings"), "the modes, the lines printed, the exit code"),
          (("gitindex",), "reads Git: what is staged, what would leave"),
          (("engine",), "one child process for every search, killed past {limit:g} s"),
          (("rules", "personal", "terms"), "{rules} rules, and your private terms"),
          (("identities", "exceptions", "lists"), "who may commit; what you let pass"))
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
APART = {"__init__", "__main__"}  # the package's version and its entry: no piece of their own


class SourceError(Exception):
    """A source not found, or not in the shape this reader knows."""


def module(root, name):
    path = Path(root) / "src" / "privacy_kit" / f"{name}.py"
    if not path.is_file():
        raise SourceError(f"src/privacy_kit/{name}.py: not found")
    return ast.parse(path.read_text(encoding="utf-8"))


def assigned(root, name, key):
    """The value a module's body gives a name, alone or in a tuple of names."""
    for node in module(root, name).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            names = [n.id for n in (target.elts if isinstance(target, ast.Tuple) else [target]) if isinstance(n, ast.Name)]
            if key in names:
                return node.value.elts[names.index(key)] if isinstance(target, ast.Tuple) else node.value
    raise SourceError(f"{name}.py: {key}: not found")


def function(root, name, key):
    for node in ast.walk(module(root, name)):
        if isinstance(node, ast.FunctionDef) and node.name == key:
            return node
    raise SourceError(f"{name}.py: {key}(): not found")


def hooks(root):
    """Each hook with the mode it runs, in the installer's order."""
    names = ast.literal_eval(assigned(root, "install", "NAMES"))
    maps = [ast.literal_eval(node.value) for node in ast.walk(function(root, "cli", "run"))
            if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Dict)]
    if len(maps) != 1 or set(maps[0]) != set(names):
        raise SourceError("cli.py: run(): not one map of install.py's hooks to their modes")
    for name in names:
        if maps[0][name] not in READS:
            raise SourceError(f"cli.py: a hook runs a mode this drawing has no words for: {maps[0][name]}")
    return [(name, maps[0][name]) for name in names]


def rules(root):
    """How many rules the kit runs: the secrets' tuple and the personal data's."""
    secrets = assigned(root, "rules", "SECRETS")
    personal = [node.value for node in ast.walk(function(root, "personal", "rules")) if isinstance(node, ast.Return)]
    if not isinstance(secrets, ast.Tuple) or len(personal) != 1 or not isinstance(personal[0], ast.Tuple):
        raise SourceError("rules.py or personal.py: not one tuple of rules")
    return len(secrets.elts) + len(personal[0].elts)


def codes(root):
    """Each exit code with its words, in order; a number that findings.py names with no words here, or words with no number, is refused."""
    named = {name.id for node in module(root, "findings").body if isinstance(node, ast.Assign) for target in node.targets
             for name in ast.walk(target) if isinstance(name, ast.Name) and name.id.isupper()}
    if named != set(CODES):
        raise SourceError(f"findings.py: an exit code with no words, or words with no code: {', '.join(sorted(named ^ set(CODES)))}")
    return sorted((ast.literal_eval(assigned(root, "findings", name)), words) for name, words in CODES.items())


def ci(root):
    path = Path(root) / "tools" / "ci.sh"
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    if [line for line in lines if re.fullmatch(r"kit( --[a-z-]+)* repository", line)] != ["kit --no-private-terms repository"]:
        raise SourceError("tools/ci.sh: not one `kit --no-private-terms repository`")


def box(node, *lines):
    return f'{node}["{"<br/>".join(lines)}"]'


def drawing(root):
    """The Mermaid text: a commit's lane, a push's lane, and what the hooks and the CI each run."""
    ci(root)
    run = hooks(root)
    boxes = {mode: box(mode, name, "reads " + READS[mode][0], *READS[mode][1:]) for name, mode in run}
    first, *others = [f"{code} {words}" for code, words in codes(root)]
    limit = ast.literal_eval(assigned(root, "engine", "TIMEOUT"))
    return "\n".join([
        "---", "config:", "  flowchart:", "    wrappingWidth: 340", "---", "flowchart TB",
        '  subgraph A["At git commit, by a person or an agent"]', "    direction LR",
        f"    {boxes['commit']} -->|\"exit 0\"| {boxes['message']} -->|\"exit 0\"| clone[(\"The commit,<br/>in your clone\")]", "  end",
        '  subgraph B["At git push"]', "    direction LR",
        f"    {boxes['push']} -->|\"exit 0\"| remote[(\"The remote\")] -->|\"after it left\"| "
        + box("ci", "A CI that runs kit repository", "reads the whole history,", "without your private terms"), "  end",
        f'  subgraph C["What each of the {WORDS[len(run) + 1]} runs (the CI, without your private terms)"]', "    direction LR",
        "    " + box("engine", "One child process searches", f"with {rules(root)} rules and your private terms,",
                     f"killed when a search passes {limit:g} s")
        + ' -->|"hits"| ' + box("lists", "Two more lists a person writes:", "who may commit; and, in files alone,", "which excerpt or whole file passes"),
        "  end", '  A -->|"what was committed"| B', "  B ~~~ C",
        # the last box stands alone under the lanes, away from the bottom right corner, which GitHub's own buttons cover (decision 159)
        '  C -->|"what is left"| ' + box("out", "Prints the place and the type,", "never the value; and exits", f"{first}: goes on",
                                         ", ".join(others[:-1]) + ",", f"{others[-1]}: stops")])


def table(root):
    """The pieces: each module of the package in one row, and no row for a module that is gone."""
    here = {path.stem for path in (Path(root) / "src" / "privacy_kit").glob("*.py")} - APART
    told = [name for names, _ in PIECES for name in names]
    if sorted(told) != sorted(here):
        raise SourceError(f"the table of the pieces: no row, or a row too many, for: {', '.join(sorted(set(told) ^ here))}")
    said = {"hooks": WORDS[len(hooks(root))], "limit": ast.literal_eval(assigned(root, "engine", "TIMEOUT")), "rules": rules(root)}
    return "\n".join(["| Piece, in `src/privacy_kit/` | What it does |", "|---|---|"]
                     + ["| " + ", ".join(f"`{name}.py`" for name in names) + f" | {words.format(**said)} |" for names, words in PIECES])


def block(root):
    return f"```mermaid\n{drawing(root)}\n```\n\n{table(root)}"
