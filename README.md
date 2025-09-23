# Felix Digital Twin · NANDA Adapter (HW2)

Wraps my CrewAI “digital twin lite” with the **NANDA Adapter** so the agent is **persistent, HTTPS-reachable, and registry-ready** on the open Agentic Web.

* Public host: `https://agent.felixwang.xyz:6001`
* Status: **End-to-end terminal workflow works** (health + send).
  I consistently **cannot log into the NANDA website** (even the general dashboard) during the submission window, so I’m submitting logs + cURL proofs per TA guidance.

---

## Demo (terminal)

```bash
# Health
curl -s https://agent.felixwang.xyz:6001/api/health
# → {"agent_id":"agentsXXXXX","status":"ok"}

# Send a message
curl -s -X POST https://agent.felixwang.xyz:6001/api/send \
  -H "Content-Type: application/json" \
  -d '{"message":"Explain your capabilities in one sentence."}'
# → {"agent_id":"...","response":"<non-echo, model-generated text>"}
```

**What you’ll see**

* JSON health OK with agent\_id.
* A concise model-generated reply (not an echo).
* Server logs show both services up (A2A on 6000, HTTPS API on 6001) and an **enrollment link** printed to the terminal.

---

## Features

* **Adapter wrapper** (`nanda_wrap.py`) that:

  * Detects `main.py` entrypoint (`handle()` or `build_agent()`).
  * Starts **A2A bridge** (`:6000`) and **HTTPS API** (`:6001`) with local certs.
  * Prints **enrollment URL** for the NANDA registry.
* **CrewAI agent** (`main.py`) that returns **plain strings** suitable for HTTP responses.
* **HTTPS** with Let’s Encrypt certs on `agent.felixwang.xyz`.

---

## Install

> Requires **Python 3.11**, an **Anthropic API key**, an **AWS EC2** host, and a **domain/subdomain**.

```bash
pip install -U pip
pip install -r requirements.txt
```

Create certs (on EC2):

```bash
sudo certbot certonly --standalone -d agent.felixwang.xyz
sudo cp -L /etc/letsencrypt/live/agent.felixwang.xyz/fullchain.pem .
sudo cp -L /etc/letsencrypt/live/agent.felixwang.xyz/privkey.pem .
sudo chown $USER:$USER fullchain.pem privkey.pem && chmod 600 *.pem
```

---

## Usage

### 1) Environment

```bash
export ANTHROPIC_API_KEY="sk-ant-…"
export DOMAIN_NAME="agent.felixwang.xyz"
```

### 2) Run the adapter

```bash
nohup python3 nanda_wrap.py > out.log 2>&1 &   # daemon
tail -f out.log                                 # watch both servers start
```

You should see:

* A2A (bridge) on `http://127.0.0.1:6000`
* HTTPS API on `https://127.0.0.1:6001`
* **Enrollment link**: `https://chat.nanda-registry.com/landing.html?agentId=…`

### 3) Verify

```bash
curl -s https://agent.felixwang.xyz:6001/api/health
curl -s -X POST https://agent.felixwang.xyz:6001/api/send \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello from curl"}'
```

---

## How it works

* **Adapter** (`nanda_wrap.py`) imports `main.py`, resolves a **callable (str→str)**, and instantiates `NANDA(handler)`.
* **A2A Bridge** serves local agent RPC on `:6000`.
* **HTTPS API** exposes client endpoints on `:6001`:

  * `GET /api/health`
  * `POST /api/send`
  * `GET /api/agents/list`
  * `POST /api/receive_message`
  * `GET /api/render`
* At startup, the adapter prints an **enrollment URL** to register in the NANDA Index.

---

## Project structure

```
.
├─ main.py          # CrewAI agent; returns plain strings
├─ nanda_wrap.py    # NANDA Adapter wrapper (A2A + HTTPS + enrollment)
├─ fullchain.pem    # HTTPS cert (copied from Let's Encrypt)
├─ privkey.pem      # HTTPS key  (copied from Let's Encrypt)
└─ requirements.txt # nanda-adapter, crewai, anthropic, langchain-anthropic
```

---

## Assignment rubric mapping

* ✅ **Adapter integration** — agent wrapped, A2A + HTTPS running.
* ✅ **Public HTTPS** — `agent.felixwang.xyz:6001` live, cURL proofs provided.
* ✅ **Registry enrollment step** — enrollment link present in logs.
* ✅ **Deliverables** — repo + README + logs/screenshot.
* ⚠️ **Registry UI screenshot** — **blocked** by inability to log in to NANDA site (see note below).

---

## What worked

* Clean boot sequence: both A2A (`:6000`) and HTTPS (`:6001`) come up reliably.
* `GET /api/health` and `POST /api/send` succeed with **non-echo** model outputs.
* Terminal logs show enrollment URL each run.

## What didn’t / limits

* I **cannot log into the NANDA website**, including the general dashboard; registry endpoint intermittently times out.
  TAs confirmed (in class chat) that **terminal logs with the enrollment link** are acceptable for HW2 while the registry is unstable.

## What I learned

* The adapter expects the agent to return a **plain string**; file-I/O based pipelines can cause empty/echo responses.
* Keeping certs in the working dir with strict perms (600) avoids HTTPS startup errors.
* Opening the right ports (6001 or proxying via 443) is essential for external cURL tests.

---

## Troubleshooting

* **`/api/health` hangs** → ensure **port 6001** open in Security Group; check `out.log` for “Running on https\://…:6001”.
* **`Received non-text response`** → make sure `main.py` returns a **string**; simplest fix is a top-level `handle(message)->str`.
* **`Failed to communicate with agent at http://localhost:6000/a2a/tasks/send`** → A2A bridge not ready; restart cleanly, confirm something listens on **6000** (`ss -ltnp`), check `out.log` for Python tracebacks.
* **Cert errors** → re-copy `fullchain.pem`/`privkey.pem` from Let’s Encrypt; `chmod 600 *.pem`; verify CN with `openssl x509 -noout -subject -in fullchain.pem`.

---

## Deliverables

* **Repo** (this code + README + `requirements.txt`).
* **Screenshot** of terminal showing:

  * Both servers started and endpoints,
  * Enrollment link (`https://chat.nanda-registry.com/...`).
* **cURL outputs** proving health + send work over HTTPS.

---

## AI Acknowledgement

Parts of this project (adapter wrapper and README polishing) were created with the assistance of AI.
I assembled and validated the deployment, networking, and terminal proofs.
