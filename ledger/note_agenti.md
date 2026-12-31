# Note tra agenti

Cose da sistemare quando si migliorerà l'agente indicato.

- **director:** in `production.md` indicare per ogni clip generata scena, parole di inizio e fine, una sola azione e motivo. L'editor le copia in `film/clips.json`. Oggi il video si giudica anche con `check_film.py`.
- **capo:** quando Francesco dice sì a una spesa, scrivere `episodes/<id>/approvals.json` così: `{"clips":[{"id":"turn","max_credits":35,"said":"parole di Francesco","date":"2026-12-30"}]}`. Senza, l'editor non può generare.
- **script-writer:** i modelli delle scene (`object-build`, `problem-hit`…) servono solo ai vecchi episodi. Per i film contano parola chiave e azione visibile.
