
# Felix Digital Twin (CrewAI)

A tiny **CrewAI** agent that acts as Felix’s “digital twin lite.” It runs a single instruction-driven task, uses a few local tools (no web browsing), prints the result to the terminal **and** saves it to `twin_response.md`.

---

## Demo

```bash
# Interactive
python main.py --ask

# One-shot instruction
python main.py --instruction "Explain my background in 3 sentences"

# Package the response
python main.py --zip
````

**What you’ll see:**

* The agent executes your instruction using a built-in Felix persona (context + style).
* Output is printed and also written to `twin_response.md`.
* A footer shows which tools were used, e.g. `Tools used: Bullet Summarizer`.

---

## Features

* **Single instruction flow** – no multi-mode complexity; perfect for demos.
* **Persona-baked outputs** – uses a Felix context & style guide for tone and content.
* **Local tools only** – deterministic helpers, no external APIs:

  * **Bullet Summarizer:** compress text to ≤5 bullets.
  * **Action-Item Extractor:** pull actionable TODOs into a checklist.
  * **Quick Stats:** word count + estimated reading time.
* **Clean CLI UX** – suppresses noisy dependency logs and appends a clear “Tools used” line.
* **Deliverables support** – `--zip` produces a hand-in zip.

---

## Install

> Requires **Python 3.9+**.

```bash
pip install -U "crewai[tools]" crewai-tools
```

Set your model provider key (example uses OpenAI-compatible env var):

```bash
export OPENAI_API_KEY="sk-..."
```

> The agent doesn’t browse the web; it only needs a chat model key to run.

---

## Usage

### Interactive

```bash
python main.py --ask
# 👋 Hi, I'm Felix's digital twin — how can I help?
# (e.g., 'Explain my background in 3 sentences')
# > introduce yourself to the class
```

**Sample output (truncated):**

```
Hello everyone, I'm Felix Yifei Wang. I hold a BS in Computer Science and Economics from Brown University and I'm currently pursuing a Master's in Design Engineering at Harvard. ...

Tools used: Bullet Summarizer
```

### One-shot instruction

```bash
python main.py --instruction "make a rap song"
```

**Sample output (truncated):**

```
Verse 1:
Yo, I'm Felix, born to innovate, ...
...
Tools used: Bullet Summarizer
```

### Zip for submission

```bash
python main.py --zip
# ✓ Zip created: ./crewai_felix.zip
```

---

## How it works

* **Agent & Task:** The agent is created with a **role**, **goal**, **backstory**, and **tools**. A task wraps your instruction with the Felix context and a style guide, then writes results to `twin_response.md`.
* **Tools:** Functions decorated with `@tool` are exposed to the model. The model decides when to call them; each tool records its own usage so the runtime can append an accurate “Tools used” footer.
* **Noise scrubbing:** Stdout/stderr from the Crew run is captured; common transient transport lines are filtered for a clean CLI.

Code reference: see `main.py`.&#x20;

---

## Project structure

```
.
├─ main.py              # the agent, task, CLI, tools, and runtime helpers
├─ twin_response.md     # generated output file (created on first run)
└─ crewai_felix.zip     # generated when running with --zip
```

---

## Assignment rubric mapping

* ✅ **Install + import CrewAI**
* ✅ **Define agent role/goal/tools + persona**
* ✅ **Run with a simple test prompt** (`--ask`)
* ✅ **Document what worked / didn’t / learned** (below)
* ✅ **Deliverables**: GitHub repo + zip

---

## What worked

* A minimal single-task pipeline is reliable and easy to demo.
* Local tools are fast and their usage is explicitly tracked in outputs.
* Log scrubbing keeps the terminal readable.

## What didn’t (or limits)

* No web/search tools by design; the agent relies solely on the provided context.
* If a model or network hiccups, you may still see occasional warnings (most are filtered).

## What I learned

* CrewAI’s `Agent` + `Task` + `Crew` primitives are enough to build a clean “digital twin” experience.
* Exposing **small, deterministic tools** gives the model useful affordances without adding latency or API risk.
* Making tool usage **auditable** (“Tools used: …”) builds trust in outputs.

---

## Troubleshooting

* **No API key found** – the script warns but some providers may still require a key; set `OPENAI_API_KEY`.
* **Noisy async warnings** – benign; most are filtered.
* **Output file missing** – rerun with a simple instruction to generate `twin_response.md`.

---

## AI Acknowledgement

Parts of this project were created with the assistance of AI.  
* The **code skeleton** was written by me, and the implementation details were expanded with AI support.  
* This **README** was drafted by me and later polished using AI for clarity and structure.  