![Lindevoort · Dynamische autorisatie](assets/cover.nl.svg)

# Mag de assistent nog een notitie opslaan?

[English](README.md) · [Alle demo’s](https://github.com/oomny-nl/identity-2027/blob/main/README.nl.md)

Een medewerker en een assistent openen hetzelfde dossier. De werkplek vereist een herbeoordeling. Controleer hoeveel notities na herstel en uitdiensttreding zijn opgeslagen.

[Bekijk de dossierdemo · 64 s](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-dynamic.nl.mp4) · [Lees de stappen](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-dynamic.nl.json)

![De stappen van de lokale proef · identity-dynamic](walkthrough.nl.gif)

## Zelf klikken

Start `make desk` en open [het lokale dossier](http://127.0.0.1:8787/#nl).
Open C-17 en zet de assistent in. Verhoog het risico en klik op **Notitie opslaan**.
De teller blijft op nul. Rond de controle af en probeer het opnieuw. Nu zie je één notitie.
Meld de medewerker uit dienst en probeer nogmaals op te slaan. De teller blijft op één.

Het scherm deelt één fictieve werkplek tussen alle tabbladen. Het is alleen bedoeld
voor de eigen machine. De instellingen simuleren personeels- en werkpleksignalen.
Elke lees- en schrijfactie roept de echte lokale MCP-tool en dossier-API aan.
De video toont acht handelingen met leestijd tussen de klikken. De browser toont de
laatste drie beslissingen. Stop met Ctrl+C en draai `make down`.

## Zelf uitvoeren

```sh
make demo LANGUAGE=nl
make test
make down
```

Vereist Docker Compose en Make. De eerste build downloadt images en pakketten. Alle scenario’s gebruiken fictieve gegevens.

## Architectuur en grenzen

```mermaid
flowchart LR
    A["Keycloak"] --> B["MCP"] --> C["FastAPI"] --> D["OpenFGA + OPA"] --> E["dossier"]
```

Werkpleksignalen, eigenaarstatus en menselijke rollen zijn gesimuleerd. De dossier-API draait in de testclient van FastAPI. MCP roept de functie lokaal aan. OpenFGA controleert de toewijzing en OPA beoordeelt de actuele context bij iedere aanroep.

Keycloak gebruikt lokale serviceaccounts als testidentiteiten, ook voor menselijke rollen. De democontainer vertrouwt de volledige testrealm.

## Lokale testresultaten

De lokale run leverde 9 geslaagde tests en de volgende uitkomsten op.

```text
01  JA     De medewerker opent het dossier.
02  JA     De agent leest hetzelfde dossier.
03  NEE    Een ander dossier valt buiten de opdracht.
04  NEE    Werkplekrisico gewijzigd. Herbeoordeling nodig.
05  JA     Herbeoordeling afgerond. Eén notitie opgeslagen.
06  NEE    De eigenaar is uit dienst. De agent stopt.
```

Met `FORMAT=json make demo` krijg je één JSON-regel per stap. Een onverwachte uitkomst stopt de demo. `make down` verwijdert de lokale demo-omgeving.

## Wat liet Microsoft Entra zien?

Volgens **What If** gold de regel voor Conditional Access alleen bij hoog risico.
De regel stond in rapportagemodus. Bij laag en gemiddeld risico sloeg Microsoft
de regel over. Op 16 december 2026 gaven beide API’s van Identity Protection
(`riskyUsers` en `riskDetections`) HTTP 200.

## Wat deed Okta bij hoog risico?

Okta beoordeelde beide aanmeldingen als hoog risico. Toen de appregel voor laag
risico gold, gaf de vangnetregel toegang. Toen de appregel voor hoog risico gold,
vroeg Okta om een passkey en keurde die goed. De client controleerde de
handtekening van het ID-token en de MFA-claim.

De schrijfopdracht hierboven wordt lokaal geweigerd. Een risicowijziging tijdens
een actieve cloudsessie en handhaving in Azure Container Apps staan nog open.

[Bekijk de metingen en beperkingen](https://github.com/oomny-nl/identity-2027/blob/main/PLATFORMS.nl.md)

IAM 2027 · Trends 1, 4, 6, 7 · [Apache-2.0](LICENSE)
