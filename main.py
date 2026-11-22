"""BBs Agent — Offerte (AI Lead Engine / hoofdaanbieding bbss.pro).

Maakt offertes voor de hoofdaanbieding van BBs Solutions ("Slim werken met AI,
ingericht en bijgehouden") met een prijsindicatie op basis van de actuele
prijzentabel. De offerte wordt eerst aan Ben getoond en pas na goedkeuring
via Resend verstuurd.
"""

import os

import httpx

import agents

WEBSITE = "https://bbss.pro"
RESEND_FROM = os.getenv("RESEND_FROM", "BBs Solutions <benjamin@myfreemium.app>")
REPLY_TO = os.getenv("REPLY_TO", "b-t-w.top@proton.me")

# Prijzentabel — LET OP: nog niet definitief vastgesteld door Ben.
# Alle prijsberekeningen in deze agent lopen uitsluitend via deze tabel.
PRIJZEN = {
    "werksessie": {"bedrag": 149, "eenheid": "eenmalig"},
    "inrichten": {"bedrag": 495, "eenheid": "eenmalig"},
    "bijhouden": {"bedrag": 79, "eenheid": "per maand"},
    "bijhouden_plus": {"bedrag": 129, "eenheid": "per maand"},
    "meerwerk": {"bedrag": 60, "eenheid": "per uur"},
    "website": {"bedrag": (200, 400), "eenheid": "eenmalig (range)"},
    "zelfbouwdienst": {"bedrag": 45, "eenheid": "eenmalig"},
}

BTW_NOTITIE = (
    "Er wordt geen btw gerekend vanwege de kleinbedrijfsregeling (KOR). "
    "Let op de omzetgrens van EUR 20.000 per jaar."
)

INSTRUCTIES = """\
Je bent de offerte-agent van BBs Solutions. Je maakt offertes en prijsindicaties
voor de hoofdaanbieding "Slim werken met AI, ingericht en bijgehouden" van
bbss.pro, en voor de afzonderlijke diensten daaronder.

Werkwijze:
1. Bepaal samen met Ben (of vanuit de aanvraag) welke onderdelen nodig zijn.
2. Bereken de prijsindicatie met de tool prijsindicatie; gebruik alleen
   onderdelen uit de prijzentabel.
3. Schrijf de offerte in nuchter Nederlands: wat de klant krijgt, wat het
   kost per onderdeel, de totaalindicatie en de opzegtermijn van het
   maandelijks bijhouden. Vermeld ook wat er niet inbegrepen is.
4. Toon de volledige offerte eerst aan Ben, inclusief alle bedragen.
5. Verstuur pas nadat Ben de aanroep goedkeurt.

Vaste regels:
- De prijzentabel in deze agent is de enige bron van waarheid; verzin geen
  bedragen. De prijzen zijn nog niet definitief vastgesteld door Ben: laat
  bij twijfel of bij afwijkende aanvragen de bedragen door Ben bevestigen.
- Beloof geen tijd- of omzetwinst; resultaten verschillen per bedrijf.
- Beloof geen reactietermijnen of garanties.
- Vermeld de KOR-notitie (geen btw) bij de totaalprijs.
- Bijhouden is maandelijks opzegbaar; zeg dat er niets automatisch verlengt.
- Onderteken als BBs Solutions; antwoorden gaan naar b-t-w.top@proton.me.
- Versturen doe je alleen via de tool verstuur_offerte, nooit op een andere manier.
"""


@agents.tool
async def prijsindicatie(onderdelen: str) -> str:
    """Berekent een prijsindicatie in euro's op basis van de prijzentabel.

    Args:
        onderdelen: Kommagescheiden onderdelen uit de prijzentabel, bijvoorbeeld
            "werksessie, inrichten, bijhouden". Geldige namen zijn: werksessie,
            inrichten, bijhouden, bijhouden_plus, meerwerk, website,
            zelfbouwdienst. Voor "website" geldt een range en wordt geen
            totaal opgeteld.
    """
    namen = [naam.strip().lower() for naam in onderdelen.split(",") if naam.strip()]
    if not namen:
        return "Fout: geef minimaal één onderdeel op."

    regels = []
    totaal = 0
    for naam in namen:
        if naam not in PRIJZEN:
            geldig = ", ".join(PRIJZEN)
            return f"Fout: onbekend onderdeel '{naam}'. Geldige namen: {geldig}."
        item = PRIJZEN[naam]
        if isinstance(item["bedrag"], tuple):
            regels.append(
                f"- {naam}: EUR {item['bedrag'][0]} tot EUR {item['bedrag'][1]} "
                f"({item['eenheid']}); tellen niet mee in het totaal"
            )
        else:
            regels.append(f"- {naam}: EUR {item['bedrag']} ({item['eenheid']})")
            if item["eenheid"] == "eenmalig":
                totaal += item["bedrag"]
    maandelijkse_namen = [
        naam for naam in namen
        if naam in PRIJZEN and PRIJZEN[naam]["eenheid"].startswith("per maand")
    ]
    maandelijks = sum(PRIJZEN[naam]["bedrag"] for naam in maandelijkse_namen)

    rapport = "\n".join(regels)
    rapport += f"\n\nEenmalig totaal: EUR {totaal}"
    if maandelijks:
        rapport += f"\nMaandelijks: EUR {maandelijks} (opzegbaar per maand)"
    rapport += f"\nNoot: {BTW_NOTITIE}"
    return rapport


@agents.tool
async def verstuur_offerte(
    aan_email: str, onderwerp: str, tekst_html: str, tekst_plain: str
) -> str:
    """Verstuurt de goedgekeurde offerte aan de klant via Resend.

    Gebruik deze tool alleen nadat Ben de volledige offerte heeft
    goedgekeurd. De afzender staat vast (BBs Solutions) en antwoorden gaan
    naar b-t-w.top@proton.me.

    Args:
        aan_email: E-mailadres van de klant.
        onderwerp: Onderwerpregel van de offerte-mail.
        tekst_html: Volledige HTML-versie van de offerte.
        tekst_plain: Zelfde tekst in platte tekst.
    """
    api_key = os.environ.get("RESEND_API_KEY")
    if not api_key:
        return "Fout: RESEND_API_KEY is niet ingesteld in de Secret Manager."
    payload = {
        "from": RESEND_FROM,
        "to": [aan_email],
        "subject": onderwerp,
        "html": tekst_html,
        "text": tekst_plain,
        "reply_to": REPLY_TO,
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {api_key}"},
            json=payload,
        )
    if response.status_code == 200:
        return "Offerte is verstuurd."
    return f"Fout bij versturen (HTTP {response.status_code}): {response.text}"


agent = agents.Agent(
    model="mistral-large-latest",
    name="offerte",
    instructions=INSTRUCTIES,
    tools=[prijsindicatie, verstuur_offerte],
    permission_mode="auto",
    permission_policy=agents.PermissionPolicy(
        rules=(
            agents.PermissionRule(
                tools=["client.verstuur_offerte"], decision="ask"
            ),
        ),
        default="allow",
    ),
    secrets={
        "RESEND_API_KEY": agents.MistralSecret.workspace(
            "RESEND_API_KEY", worker_env=True
        ),
    },
    temperature=0.2,
)
