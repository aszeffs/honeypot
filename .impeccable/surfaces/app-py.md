---
version: 1
slug: "app-py"
primary_target: "app.py"
related_targets: []
---

# Analyst dashboard

## Surface

Operate surface for cybersecurity learners reviewing synthetic, locally generated SSH sessions. The task is to find a lab session, inspect its ordered events, and mark it `new` or `reviewed`. Show only the retained fields defined by the project: event type, UTC timestamp, session ID, test-client source IP, attempted username, command input where present, and review status. Keep the simulation and host-only boundary explicit. The first viewport should make one end-to-end session immediately understandable; search, filtering, triage, and refresh remain available.

## Direction contract

THESIS: A lab session reads as one journey, with each event legible in sequence; the dashboard stays a familiar analyst tool rather than a travel artifact.

OWN-WORLD: Jet-age airline ticket wallets contribute carrier navy, signal red, crisp white stock, carbon-purple tabular numerals, and one serial-number treatment. Standard web navigation, search, filters, tables, buttons, and timeline controls remain familiar.

STORY: Recognize locally generated simulation, select a session, read its ordered interaction events, then mark the session new or reviewed.

FIRST VIEWPORT: A host-only/simulated status appears in the header. Search and review filters sit above a session table; the selected session's detail and ordered timeline sit beside it. Session IDs use the carbon-purple serial treatment; review status is explicit text.

FORM: Fourth grounded direction, Jet-age Ticket Wallet. seed: fee4593c6d48ef45.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Unresolved

No unresolved visual decisions. The application host-only address is fixed by the lab network (`192.168.56.10`); the dashboard must not bind to a public or wildcard interface.
