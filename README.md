# Integration Studio — CloudEagle hiring assignment

A small local prototype that converts SaaS API documentation into a downloadable,
read-only Python client. No React build, Docker, database or cloud account is needed.

## Run on Windows (PowerShell in VS Code)

Extract the ZIP to a new folder, open **IntegrationBuilder** in VS Code and run:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
code .env
```

Paste your Google AI Studio key after `GEMINI_API_KEY=` in .env, then save.
The key is optional for Sample mode. The default model is configurable; if your
key has access to a different Flash model, set GEMINI_MODEL to its exact model ID.

```powershell
.\venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Do not expose this unauthenticated prototype to the internet.
If port 8000 is busy, stop the old project or use `--port 8001`.

## Demonstration (2 minutes)

1. Select **Sample workspace** and click **Run sample integration**.
2. Review the generated code, authentication, users, usage, pagination and download.
3. View validation. Five synthetic checks should pass; acknowledge the limitations.
4. Select **Documentation → Generate with AI**. Paste the contents of
   `docs/example-api.txt`, then click Generate integration to demonstrate a real
   Gemini call (requires your key). The example API is fictional; the AI call is real.
5. Try the Calendly documentation URL from the brief. If it fails to extract,
   paste the relevant official API reference, including base URL, auth and GET paths.
   The prototype cannot render JavaScript, crawl multi-page API docs, infer missing
   required identifiers or implement arbitrary OAuth flows.

## Architecture

Browser (plain HTML/CSS/JS) → FastAPI → public HTTPS fetch or pasted docs →
Gemini JSON plan → conservative evidence checks → trusted Python template →
offline mock tests → preview/download.

Gemini extracts variable details, not executable code. The same fixed client class
is used by the downloadable file and mock test runner. This minimizes unsafe code
generation and is easier to understand than an arbitrary-code execution service.
The generated Python file uses requests for actual API calls. Set SAAS_API_TOKEN
in your own shell when using it, and review the code and API host first.
The mock tests never use real tokens or connect to a real SaaS API.

## Run tests

```powershell
.\venv\Scripts\python.exe -m unittest -v
```

Six tests cover a mocked Gemini workflow, the sample endpoint, undocumented paths, private documentation
addresses, unsupported usage and model text remaining data instead of executable code.
The live Gemini call needs your key and has not been verified in the build environment.

## Submission

- Source code: this folder (never upload .env or venv).
- Prototype: run locally and record a short demo if requested.
- Safeguards and model rationale: docs/SAFEGUARDS.md.
- Design: import the three editable SVG artboards in docs/figma/ into Figma;
  create a Figma file and share its link. These are design assets, not a native
  Figma file or already-published link.

## Limitations

Supported auth: bearer and API-key header. Supported endpoints: documented GET
without path variables or mandatory query parameters other than page/cursor pagination.
Supports root-level paging fields, not nested or link-based pagination.
Documentation URL fetch is one page only; paste relevant text for JS-heavy sites.
No real API certification, production infrastructure, user authentication, persistent
storage, arbitrary code execution, or actual production deployment is included.
