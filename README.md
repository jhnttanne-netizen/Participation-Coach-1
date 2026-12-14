# Participation Coach (DA200-2 Demo Day, Haneul Jang)

AI feedback on class participation for Taejae students. Students see their own feedback right away, marked
"Not approved by professor" until the professor approves it. The coach shows skill levels and a participation
record, never a grade, and compares me only with my own past.

Folders
- prototype/   Clickable prototype (one HTML file, mock data). Open prototype/index.html in a browser.
- extension/   Chrome extension (Manifest V3). chrome://extensions, Developer mode, Load unpacked, choose this folder.
- backend/     Python skeleton: ingestion, scoring (AI prompt + rule-based baseline), professor approval badge, analytics, evaluation. Run: python backend/run_demo.py

AI-use note: the code was written with Claude (Anthropic). I set the rules and tested it: prototype in 3 modes (no AI, mocked AI, AI refused),
extension loaded in Chromium, backend run end to end with sample data. Not verified: scoring with the real AI on real classes, security audit.

No API keys, passwords or real student data are in this repository. Sample data is mock data.
