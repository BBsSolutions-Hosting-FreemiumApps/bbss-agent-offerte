# AGENTS.md — bbss-agent-offerte

## Project
Managed agent (Mistral Agents SDK 1.1.3) die offertes met prijsindicatie maakt voor
de hoofdaanbieding van bbss.pro. Versturen vereist expliciete goedkeuring van Ben
(permission rule decision="ask" op verstuur_offerte).

## Vaste regels voor elke AI-assistent op deze repository
1. Audit eerst: bij elke wijzigingsopdracht eerst een ronde die alleen
   rapporteert. Fixes pas na expliciete goedkeuring van Ben.
2. Nooit twee AI-tools tegelijk op dezelfde repository.
3. Antwoorden in het Nederlands; code, identifiers en termen mogen Engels zijn.
4. Geen nieuwe dependencies zonder overleg met Ben.
5. Secrets (RESEND_API_KEY) staan in de Mistral Studio Secret Manager en komen
   nooit in deze repository.
6. De prijzentabel `PRIJZEN` in `main.py` is nog niet definitief vastgesteld door
   Ben; wijzig bedragen alleen na expliciete instructie.
7. Nooit bedragen buiten de prijzentabel verzinnen of beloften toevoegen over
   tijdswinst, reactietermijnen of garanties.
