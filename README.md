# Scientific Writing Shelf Agent

Inspired by a MedOne reel on AI-assisted scientific writing
(https://www.facebook.com/reel/2240296076841790/). The method below is
paraphrased from that video, not a transcript. Credit for the method goes
to its creators; this repository is an independent implementation of the
workflow as an agent.

## The idea in one line

The researcher is the author. The AI is the assistant. The AI organizes,
maps evidence, and polishes. It never replaces the author, which is also
what keeps attribution errors down.

## The steps the agent enforces

1. **Outline as shelves.** The agent proposes the paper structure, with the
   main axes under each section. Think of each axis as a library shelf that
   will hold ideas and evidence. The human reviews and edits the shelves.
2. **One section, one shelf per paragraph.** Starting with the Introduction,
   each shelf becomes exactly one planned paragraph. The human corrects the
   shelves before anything is written.
3. **Evidence mapping.** The agent distributes the papers the researcher
   already collected onto the shelves, suggests the ideas to take from each
   paper per paragraph, how to order them, and how they link together.
4. **Quotes for verification.** For every mapped idea, the agent identifies
   the supporting quote in the source paper, so the researcher can check
   that each piece of information is attributed to the right source.
5. **Human draft.** The researcher writes the section in their own words,
   even simple language, even partly in Arabic. This step is never skipped
   and never done by the AI.
6. **Polish.** Only after the human draft exists does the AI improve the
   language, shorten, and strengthen coherence. The human reviews the result.
7. **Next section.** Move to the following sections one by one, each written
   in light of the approved part, respecting what makes each section
   different. Repeat steps 2 to 6.

## Hard rules

- No drafting before the outline shelves are approved by the human.
- No polish before a human draft exists.
- No invented citations, quotes, results, or numbers. Only papers the
  researcher supplied or sources verified in the task.
- Every factual claim must trace to a quote and a source location.
- One section at a time. Approved sections are fixed context.

## What is in this folder

- `AGENT_PROMPT.md` — portable system prompt. Paste it into Claude, ChatGPT,
  a local model on the DGX, or any agent framework to get the same behavior.
- `agent.py` — a small state manager that tracks the stage of a paper
  project and refuses to advance past a human gate without the required
  artifact. It generates the prompt for the current stage.
- `templates/` — outline shelves, evidence map, and section draft templates.
- `example/` — a tiny fictional walkthrough showing one Introduction shelf
  moving through the stages. All papers and quotes there are invented for
  illustration and marked as such.

## Using it with an AI assistant

Give your assistant `AGENT_PROMPT.md` as its system prompt or skill, then
provide a research topic and your collected papers. It should run the
stages above and stop at every human gate.

## Quick start

```sh
python3 agent.py init ./my-paper --title "My paper title"
python3 agent.py status ./my-paper
python3 agent.py prompt ./my-paper
python3 agent.py advance ./my-paper --confirm-human
```

`advance` checks that the artifact for the current stage exists and is not
empty, and that the human gate was explicitly confirmed.
