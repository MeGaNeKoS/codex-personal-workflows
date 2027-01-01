import argparse
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

CASE_MEMBERS = {"id", "do", "as", "given", "with", "expect", "after", "sample", "source", "path", "step"}
EXPECT_MEMBERS = {"result", "outcome", "fields", "seen", "absent_anywhere", "within"}
VALUE_FORMS = {
    "contains", "absent", "count", "min", "max", "order", "unchanged",
    "same_as", "not_same_as", "later_than", "absent_anywhere", "within",
}
OUTCOMES = {"ok", "refused"}
STATES_NAMING_A_RUN = ("test", "installed_run")
MAP_STATES = (*STATES_NAMING_A_RUN, "defect", "wrong_case", "not_testable")
ANY_INPUT = "with.*"


@dataclass
class Words:
    known: set = field(default_factory=set)
    defaults: set = field(default_factory=set)


@dataclass(frozen=True)
class MapRow:
    case_id: str
    state: str
    test: str
    note: str


def read_json_lines(path):
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as error:
            raise SystemExit(f"{path}:{number}: not JSON: {error}") from error
    return rows


def read_words(path):
    words = Words()
    for row in read_json_lines(path):
        entry = (row["dimension"], row["word"])
        if entry in words.known or not row.get("meaning"):
            raise SystemExit(f"{path}: {entry} stands twice or has no meaning")
        words.known.add(entry)
        if row.get("default"):
            words.defaults.add(entry)
    return words


def read_operations(path):
    operations = json.loads(path.read_text(encoding="utf-8"))["operations"]
    for name, operation in operations.items():
        for result, entry in operation.get("results", {}).items():
            if entry.get("outcome") not in OUTCOMES:
                raise SystemExit(f"{path}: {name}: {result} needs an outcome of {sorted(OUTCOMES)}")
    return operations


def read_map(folder):
    rows = []
    for path in sorted(folder.glob("*.tsv")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            cells = line.split("\t")
            if len(cells) != 4:
                raise SystemExit(f"{path}:{number}: needs id, state, test, note")
            rows.append(MapRow(*cells))
    return rows


def outcome_of(case, operation):
    expect = case.get("expect", {})
    if "result" in expect:
        return operation.get("results", {}).get(expect["result"], {}).get("outcome")
    return expect.get("outcome")


def shape_errors(case):
    for name in ("id", "do"):
        if not isinstance(case.get(name), str):
            yield f"{name} is one name"
    if not isinstance(case.get("as", ""), str):
        yield "as is one word"
    for name in ("given", "with"):
        member = case.get(name, {})
        if not isinstance(member, dict) or not all(isinstance(word, str) for word in member.values()):
            yield f"{name} holds one word for each name"
    expect = case.get("expect", {})
    if not isinstance(expect, dict):
        yield "expect is an object"
        return
    for name, kind in (("result", str), ("outcome", str), ("fields", dict)):
        if name in expect and not isinstance(expect[name], kind):
            yield f"expect {name} has the wrong type"


def form_errors(case):
    unknown_members = set(case) - CASE_MEMBERS
    if unknown_members:
        yield f"unknown member {sorted(unknown_members)}"
    if not case.get("source"):
        yield "no source"
    if not case.get("expect") and not case.get("after"):
        yield "no result"
    if ("path" in case) != ("step" in case):
        yield "path and step go together"
    expect = case.get("expect", {})
    unknown_answers = set(expect) - EXPECT_MEMBERS
    if unknown_answers:
        yield f"unknown member of expect {sorted(unknown_answers)}"
    if "outcome" in expect and expect["outcome"] not in OUTCOMES:
        yield f"outcome is one of {sorted(OUTCOMES)}"
    if "outcome" in expect and "result" in expect:
        yield "result already says the outcome"
    for name, value in expect.get("fields", {}).items():
        if isinstance(value, dict) and not set(value) <= VALUE_FORMS:
            yield f"field {name} has an unknown form {sorted(set(value) - VALUE_FORMS)}"


def word_errors(case, words):
    used = [("as", case["as"])] if "as" in case else []
    used += [(f"given.{dimension}", word) for dimension, word in case.get("given", {}).items()]
    for dimension, word in used:
        if (dimension, word) not in words.known:
            yield f"{dimension}: {word} is not in the word list"
        elif (dimension, word) in words.defaults:
            yield f"{dimension}: {word} is the default, leave it out"
    for name, word in case.get("with", {}).items():
        if not {(f"with.{name}", word), (ANY_INPUT, word)} & words.known:
            yield f"with.{name}: {word} is not in the word list"


def contract_errors(case, operations):
    operation = operations.get(case["do"])
    if operation is None:
        yield f"{case['do']} is not in the contract"
        return
    for name in case.get("with", {}):
        if name not in operation.get("inputs", {}):
            yield f"{case['do']} has no input {name}"
    expect = case.get("expect", {})
    results = operation.get("results", {})
    if "result" in expect and expect["result"] not in results:
        yield f"{case['do']} has no result {expect['result']}"
    known_fields = {*operation.get("fields", []), *results.get(expect.get("result"), {}).get("fields", [])}
    for name in expect.get("fields", {}):
        if name.split(".")[0] not in known_fields:
            yield f"{case['do']} has no field {name}"


def split_by_shape(cases):
    well_formed, errors = [], []
    for case in cases:
        found = list(shape_errors(case))
        errors += [f"{case.get('id', '?')}: {text}" for text in found]
        if not found:
            well_formed.append(case)
    return well_formed, errors


def find_case_errors(cases, words, operations):
    errors = []
    seen_ids = set()
    for case in cases:
        case_id = case["id"]
        if case_id in seen_ids:
            errors.append(f"{case_id}: the id is used twice")
        seen_ids.add(case_id)
        found = [*form_errors(case), *word_errors(case, words), *contract_errors(case, operations)]
        errors += [f"{case_id}: {text}" for text in found]
    return errors


def situation_key(case):
    deciding_members = [case.get(name) for name in ("do", "as", "given", "with", "path", "step")]
    return json.dumps(deciding_members, sort_keys=True)


def literal_answers(case, operations):
    expect = case.get("expect", {})
    answers = {"result": expect["result"]} if "result" in expect else {}
    outcome = outcome_of(case, operations.get(case["do"], {}))
    if outcome:
        answers["outcome"] = outcome
    for name, value in expect.get("fields", {}).items():
        if not isinstance(value, dict) and value != "present":
            answers[name] = value
    return answers


def group_by(cases, key):
    groups = defaultdict(list)
    for case in cases:
        groups[key(case)].append(case)
    return [group for group in groups.values() if len(group) > 1]


def result_key(case):
    return situation_key(case) + json.dumps([case.get("expect"), case.get("after")], sort_keys=True)


def clashing_answers(group, operations):
    values = defaultdict(set)
    for case in group:
        for name, value in literal_answers(case, operations).items():
            values[name].add(json.dumps(value, sort_keys=True))
    return sorted(name for name, found in values.items() if len(found) > 1)


def join_ids(group):
    return ", ".join(case["id"] for case in group)


def find_doubles(cases):
    return [join_ids(group) for group in group_by(cases, result_key)]


def find_contradictions(cases, operations):
    return [
        f"{join_ids(group)}: differ in {', '.join(clashes)}"
        for group in group_by(cases, situation_key)
        if (clashes := clashing_answers(group, operations))
    ]


def operation_gaps(operation, cases, default_caller):
    if all(outcome_of(case, operation) == "refused" for case in cases):
        yield "no case of success"
    callers = {case.get("as", default_caller) for case in cases}
    yield from (f"caller {word}" for word in operation.get("callers", []) if word not in callers)
    results = {case.get("expect", {}).get("result") for case in cases}
    yield from (f"result {name}" for name in operation.get("results", {}) if name not in results)
    used_classes = {pair for case in cases for pair in case.get("with", {}).items()}
    for name, classes in operation.get("inputs", {}).items():
        yield from (f"{name} {word}" for word in classes if (name, word) not in used_classes)


def find_gaps(cases, operations, words):
    default_caller = next((word for dimension, word in words.defaults if dimension == "as"), None)
    by_operation = defaultdict(list)
    for case in cases:
        by_operation[case["do"]].append(case)
    return [
        f"{name}: {gap}"
        for name, operation in sorted(operations.items())
        for gap in operation_gaps(operation, by_operation[name], default_caller)
    ]


def find_map_errors(rows, case_ids):
    errors = []
    for case_id, count in Counter(row.case_id for row in rows).items():
        if case_id not in case_ids:
            errors.append(f"map: {case_id} is no case")
        if count > 1:
            errors.append(f"map: {case_id} stands {count} times")
    for row in rows:
        if row.state not in MAP_STATES:
            errors.append(f"map: {row.case_id} has the unknown state {row.state}")
        elif row.state in STATES_NAMING_A_RUN and not row.test:
            errors.append(f"map: {row.case_id} names no test or run")
        elif row.state not in STATES_NAMING_A_RUN and not row.note:
            errors.append(f"map: {row.case_id} gives no reason")
    return errors


def count_states(rows, case_ids, passed_tests):
    states = Counter(row.state for row in rows)
    lines = [f"cases {len(case_ids)}", f"open {len(case_ids - {row.case_id for row in rows})}"]
    lines += [f"{state} {states[state]}" for state in MAP_STATES]
    if passed_tests is None:
        return [*lines, "covered unknown, give --passed"]
    covered = {row.case_id for row in rows if row.state == "test" and row.test in passed_tests}
    return [*lines, f"covered {len(covered & case_ids)}"]


def print_section(title, lines):
    print(f"{title}: {len(lines)}")
    for line in lines:
        print(f"  {line}")


def parse_arguments():
    parser = argparse.ArgumentParser(description="Check a folder of behavior cases.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--passed", type=Path, help="names of the tests that passed, one on a line")
    return parser.parse_args()


def main():
    arguments = parse_arguments()
    folder = arguments.folder
    operations = read_operations(folder / "contract.json")
    words = read_words(folder / "words.jsonl")
    cases = [case for path in sorted((folder / "cases").rglob("*.jsonl")) for case in read_json_lines(path)]
    rows = read_map(folder / "map")
    passed_tests = None
    if arguments.passed:
        passed_tests = set(arguments.passed.read_text(encoding="utf-8").splitlines())

    well_formed, errors = split_by_shape(cases)
    case_ids = {case["id"] for case in cases if isinstance(case.get("id"), str)}
    errors += find_case_errors(well_formed, words, operations) + find_map_errors(rows, case_ids)
    doubles, contradictions = find_doubles(well_formed), find_contradictions(well_formed, operations)
    print_section("errors", errors)
    print_section("doubles", doubles)
    print_section("contradictions", contradictions)
    print_section("gaps", find_gaps(well_formed, operations, words))
    print("\n".join(count_states(rows, case_ids, passed_tests)))
    return 1 if errors or doubles or contradictions else 0


if __name__ == "__main__":
    sys.exit(main())
