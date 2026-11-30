"""The reserve's generator, run in a child of its own by evaluation/reader.py's `load`: the standard library first, then
the generator's folder; its seed, then each case, built, as a line of JSON; a case whose build raised, or whose build JSON
cannot write, as its id and its class, never its message (decision 84, its note; P9's expectation, D1), an id JSON cannot
write as none, which the reader names as the interface's; and any other error as its class, with exit 1. A file of its own,
never code in a string, so that the mutants' form check and observer read it (decision 89).
Usage: python -I -B evaluation/generator_child.py <the generator's folder> <the output file>"""
import base64, json, sys
folder, out = sys.argv[1], sys.argv[2]


def plain(value):
    if isinstance(value, bytes):
        return {"__bytes__": base64.b64encode(value).decode()}
    if isinstance(value, dict):
        return {key: plain(item) for key, item in value.items()}
    return [plain(item) for item in value] if isinstance(value, (list, tuple)) else value


with open(out, "w") as handle:
    try:
        sys.path.insert(0, folder)
        import reserve
        handle.write(json.dumps({"seed": reserve.SEED}) + "\n")
        for case_id in reserve.cases():
            try:  # one case's build and its line: its id and its class, never its message (decision 84, its note; D1)
                built = plain(reserve.build(case_id))
                line = json.dumps({"id": case_id, "case": built})
            except Exception as error:
                line = json.dumps({"id": case_id if isinstance(case_id, str) else None, "error": type(error).__name__})
            handle.write(line + "\n")
    except BaseException as error:
        handle.write(json.dumps({"error": type(error).__name__}) + "\n")
        sys.exit(1)
