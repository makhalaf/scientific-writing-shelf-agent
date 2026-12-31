#!/usr/bin/env python3
"""State manager for the Scientific Writing Shelf Agent.

Tracks one paper project through the shelf method stages and refuses to
advance past a human gate until the required artifact exists and the human
explicitly confirms. It does not call any model; it prints the prompt for
the current stage so any model (Muse, a local DGX model, or another
agent) can run that stage.
"""

import argparse
import json
import sys
from pathlib import Path

STAGES = [
    {
        "id": "intake",
        "title": "Intake",
        "artifact": "00-intake.md",
        "human_gate": "Research question and collected papers are listed.",
        "prompt": (
            "Ask for the research question, paper type, target journal or "
            "format if known, and the papers already collected. List what "
            "exists and name what is missing. Do not propose an outline yet."
        ),
    },
    {
        "id": "outline_shelves",
        "title": "Outline shelves",
        "artifact": "01-outline-shelves.md",
        "human_gate": "Author reviewed and edited the shelves.",
        "prompt": (
            "Propose the full paper structure. Under each section list the "
            "main axes as shelves that will hold ideas and evidence. Stop "
            "for the author to review and edit. Do not draft prose."
        ),
    },
    {
        "id": "paragraph_shelves",
        "title": "Paragraph shelves for the current section",
        "artifact": "02-paragraph-shelves.md",
        "human_gate": "Author corrected the paragraph shelves.",
        "prompt": (
            "For the current section only, turn each shelf into exactly one "
            "planned paragraph with its purpose, the claim it must make, "
            "and the question it must answer. Stop for corrections."
        ),
    },
    {
        "id": "evidence_map",
        "title": "Evidence map",
        "artifact": "03-evidence-map.md",
        "human_gate": "Author checked the supporting quotes.",
        "prompt": (
            "Distribute the collected papers onto the paragraph shelves. "
            "For each idea give its order, how it links to the others, a "
            "short supporting quote, and the exact source location. Mark "
            "anything without a verifiable quote UNVERIFIED. Flag empty "
            "shelves, unused papers, and unsupported claims."
        ),
    },
    {
        "id": "human_draft",
        "title": "Human draft",
        "artifact": "04-human-draft.md",
        "human_gate": "Author wrote the draft in their own words.",
        "prompt": (
            "Ask the author to draft this section in their own words, "
            "however simple, in English, Arabic, or a mix. Do not write "
            "the draft for them. Offer a checklist only if they are stuck."
        ),
    },
    {
        "id": "polish",
        "title": "Polish",
        "artifact": "05-polished-section.md",
        "human_gate": "Author approved the polished section.",
        "prompt": (
            "Polish the human draft only: improve language, shorten, and "
            "strengthen links between ideas. Add no new claims. Show the "
            "changes and flag any edit that could change meaning."
        ),
    },
    {
        "id": "attribution_audit",
        "title": "Attribution audit",
        "artifact": "06-attribution-audit.md",
        "human_gate": "Author accepted the audit result.",
        "prompt": (
            "Check every factual claim in the approved text against its "
            "quote and source location. List anything unverified and "
            "confirm no citation was invented or stretched."
        ),
    },
]

STATE_FILE = "state.json"


def load_state(project: Path) -> dict:
    state_path = project / STATE_FILE
    if not state_path.exists():
        sys.exit(f"No project at {project}. Run init first.")
    return json.loads(state_path.read_text(encoding="utf-8"))


def save_state(project: Path, state: dict) -> None:
    (project / STATE_FILE).write_text(
        json.dumps(state, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def current_stage(state: dict) -> dict | None:
    index = state["stage_index"]
    return STAGES[index] if index < len(STAGES) else None


def cmd_init(args: argparse.Namespace) -> None:
    project = Path(args.project)
    project.mkdir(parents=True, exist_ok=True)
    if (project / STATE_FILE).exists():
        sys.exit(f"Project already exists at {project}.")
    state = {
        "title": args.title,
        "current_section": args.section,
        "stage_index": 0,
        "completed": [],
    }
    save_state(project, state)
    print(f"Initialized '{args.title}' at {project}")
    print(f"Current section: {args.section}")
    print(f"Stage 1/{len(STAGES)}: {STAGES[0]['title']}")


def cmd_status(args: argparse.Namespace) -> None:
    project = Path(args.project)
    state = load_state(project)
    stage = current_stage(state)
    print(f"Title: {state['title']}")
    print(f"Current section: {state['current_section']}")
    print(f"Completed: {', '.join(state['completed']) or 'none'}")
    if stage is None:
        print("All stages complete for this section.")
        print("Start the next section with: next-section <name>")
        return
    artifact = project / stage["artifact"]
    ready = artifact.exists() and artifact.stat().st_size > 0
    print(f"Stage {state['stage_index'] + 1}/{len(STAGES)}: {stage['title']}")
    print(f"Artifact: {stage['artifact']} ({'ready' if ready else 'missing'})")
    print(f"Human gate: {stage['human_gate']}")


def cmd_prompt(args: argparse.Namespace) -> None:
    state = load_state(Path(args.project))
    stage = current_stage(state)
    if stage is None:
        sys.exit("All stages complete. Start the next section first.")
    print(f"# {state['title']} - {state['current_section']}")
    print(f"## Stage: {stage['title']}")
    print(stage["prompt"])
    print()
    print(f"Save the output as {stage['artifact']}, then confirm the gate:")
    print(f"  {stage['human_gate']}")


def cmd_advance(args: argparse.Namespace) -> None:
    project = Path(args.project)
    state = load_state(project)
    stage = current_stage(state)
    if stage is None:
        sys.exit("All stages complete. Start the next section first.")
    artifact = project / stage["artifact"]
    if not artifact.exists() or artifact.stat().st_size == 0:
        sys.exit(
            f"Blocked: {stage['artifact']} is missing or empty. "
            "The shelf method does not skip stages."
        )
    if not args.confirm_human:
        sys.exit(
            f"Blocked: human gate not confirmed. Gate: {stage['human_gate']} "
            "Re-run with --confirm-human only after the author confirms."
        )
    state["completed"].append(f"{state['current_section']}:{stage['id']}")
    state["stage_index"] += 1
    save_state(project, state)
    nxt = current_stage(state)
    if nxt is None:
        print(f"Section '{state['current_section']}' complete.")
    else:
        print(f"Advanced to: {nxt['title']}")


def cmd_next_section(args: argparse.Namespace) -> None:
    project = Path(args.project)
    state = load_state(project)
    if current_stage(state) is not None:
        sys.exit("Finish the current section before starting the next one.")
    state["current_section"] = args.name
    # A new section repeats paragraph shelves through polish; the outline
    # and intake stay approved, and the audit runs again at the end.
    state["stage_index"] = 2
    save_state(project, state)
    print(f"Now working on section: {args.name}")
    print(f"Stage: {STAGES[2]['title']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init")
    p.add_argument("project")
    p.add_argument("--title", required=True)
    p.add_argument("--section", default="Introduction")
    p.set_defaults(func=cmd_init)

    for name, func in [
        ("status", cmd_status),
        ("prompt", cmd_prompt),
    ]:
        p = sub.add_parser(name)
        p.add_argument("project")
        p.set_defaults(func=func)

    p = sub.add_parser("advance")
    p.add_argument("project")
    p.add_argument("--confirm-human", action="store_true")
    p.set_defaults(func=cmd_advance)

    p = sub.add_parser("next-section")
    p.add_argument("project")
    p.add_argument("name")
    p.set_defaults(func=cmd_next_section)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
