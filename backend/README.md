# Participation Coach: backend skeleton (DA200 Lessons 23 to 26)

Run the whole backstage with no API key:  python run_demo.py
(set ANTHROPIC_API_KEY and `pip install anthropic` to score with a real LLM; without it the rule-based scorer is used)

coach/schema.sql   Data model (L24: relational storage)
coach/rubric.py    The professor's rubric as data
coach/scorer.py    Prompt, LLM call (server-side), validation, rule-based baseline (L25)
coach/pipeline.py  Ingest, process, score, optional professor approval badge, analytics, participation record (L23, L24)
coach/evaluate.py  Agreement with the professor, edit rate, per-group check (L25, L26)
coach/app.py       API with role checks and delete-on-request (needs fastapi, uvicorn)

Not production-ready: auth is stubbed (use the LTI launch), SQLite is for the demo (use PostgreSQL), no retries or queue,
and the Engageli export format is assumed to be CSV (time, speaker, text). Confirm the real export or API with Taejae IT.
