Setup and run (Windows PowerShell)

1) Create a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Install dependencies from `requirements.txt`:

```powershell
python -m pip install -r requirements.txt
```

Notes about LanguageTool:
- `language-tool-python` can use a local LanguageTool server (recommended for privacy) which requires Java and the LanguageTool jar.
- If you prefer not to run a local Java server, `language-tool-python` will try to use the public LanguageTool API by default but may be subject to rate limits.
- To run a local server, download LanguageTool from https://languagetool.org/download/ and start it with Java (`java -jar languagetool-server.jar`).

3) Run the FastAPI app (from repository root):

```powershell
uvicorn backend.main:app --reload
```

If you added `language-tool-python` but didn't run a local LanguageTool server, the code will fall back to using `python-spellchecker` if available, then to lightweight fuzzy matching for skill tokens.
