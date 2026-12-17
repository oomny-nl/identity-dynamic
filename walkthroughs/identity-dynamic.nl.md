# Mag de assistent nog een notitie opslaan?

[Terug naar de demo](../README.nl.md) · [Opname · 64 s](identity-dynamic.nl.mp4)

Lokaal dossier · fictieve gegevens

| Stap | Gebeurtenis | Uitkomst | Detail |
| --- | --- | --- | --- |
| 1 | Medewerker opent C-17. | 200 | `medewerker 7 / lezen` |
| 2 | Assistent leest hetzelfde dossier. | 200 | `assistent 4 / lezen` |
| 3 | Werkplekrisico verhoogd. | – | `werkplek / controle nodig` |
| 4 | Opslaan geweigerd. Nul notities. | 403 | `assistent 4 / opslaan / controle nodig` |
| 5 | Controle afgerond. | – | `werkplek / goedgekeurd` |
| 6 | Eén notitie opgeslagen. | 200 | `assistent 4 / opslaan / toegestaan` |
| 7 | Medewerker uit dienst gemeld. | – | `eigenaar uit dienst` |
| 8 | Nieuwe poging geweigerd. Nog steeds één notitie. | 403 | `assistent 4 / opslaan / geweigerd` |
