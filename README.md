# bbss-agent-offerte

Managed agent van BBs Solutions, gebouwd met de Mistral Agents SDK (versie 1.1.3).
De agent maakt offertes voor de hoofdaanbieding van bbss.pro ("Slim werken met AI,
ingericht en bijgehouden") en de afzonderlijke diensten. Prijsindicaties komen uit
de prijzentabel in `main.py`; de offerte wordt eerst aan Ben getoond en pas na
goedkeuring via Resend verstuurd.

## Wat de agent doet
- Berekent prijsindicaties met de tool `prijsindicatie` (eenmalig totaal en
  maandelijks bedrag, exclusief btw vanwege de KOR).
- Schrijft een nuchtere offerte in het Nederlands, inclusief wat niet is
  inbegrepen, de opzegtermijn van het bijhouden en de KOR-notitie.
- Toont de volledige offerte aan Ben en verstuurt daarna via Resend.

## Let op: prijzen nog niet definitief
De prijzentabel (`PRIJZEN` in `main.py`) is een voorstel en is nog niet definitief
vastgesteld door Ben. Bij twijfel laat de agent bedragen door Ben bevestigen.

## Bestanden
- `main.py` — definitie van de agent, de prijzentabel en de twee tools
- `pyproject.toml` — projectnaam en dependencies
- `.env.example` — voorbeeldomgeving voor lokaal gebruik
- `AGENTS.md` — vaste werkwijze voor AI-assistenten op deze repository

## Benodigdheden
- Python 3.12 of nieuwer
- uv (https://docs.astral.sh/uv/)
- Een MISTRAL_API_KEY met workflows ingeschakeld (Mistral Studio)
- De GitHub-connector gekoppeld in Mistral Studio (nodig voor de deploy)

## Secrets (Mistral Studio Secret Manager)
| Naam | Doel |
| --- | --- |
| RESEND_API_KEY | Versturen van offertes via Resend |

De omgevingsvariabelen `RESEND_FROM` (standaard `BBs Solutions <benjamin@myfreemium.app>`)
en `REPLY_TO` (standaard `b-t-w.top@proton.me`) mogen desgewenst worden aangepast.

## Installeren en deployen
```bash
uv sync
cp .env.example .env   # vul MISTRAL_API_KEY in
uv run --env-file .env agents deploy
```

Na een geslaagde deploy is de agent zichtbaar en bruikbaar in Vibe onder Agents.
