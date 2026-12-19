"""/pn – Gildenleitung schickt einem Mitglied eine Privatnachricht über den Bot (ab Bot 1.5.133, Wunsch des Nutzers
14.11.2026: Uploader-Anleitung per PN vom Discord-Bot).

- Nur Gildenchef und Offiziere (is_creator). Empfänger: ein Mitglied des Servers, nie ein Bot.
- Der Text wird in einem Formular (Modal) geschrieben bzw. aus einer Vorlage vorausgefüllt und vor dem Senden
  angezeigt; der Absender sieht im Formular genau, was geschickt wird.
- Im Protokoll steht nur, DASS eine PN ging (Empfänger-ID, Länge) – nie der Text.
- Keine Dateien, keine Erwähnungen (@everyone/@here/Rollen werden nicht ausgelöst).
Ohne Discord testbar (tests/test_pn.py).
"""
from __future__ import annotations

MAX_LEN = 1900          # Discord-Nachricht: 2000 Zeichen; Platz für den Kopf

VORLAGEN = {
    "uploader": (
        "Hi, so richtest du den Uploader ein:\n\n"
        "1. Das Python-Fenster (\"ist bereits installiert\") einfach mit X schliessen – Python ist schon drauf.\n"
        "2. Uploader herunterladen:\n"
        "   https://github.com/andreasuhlmann78-create/raidmaster/raw/main/download/RaidMasterUploader.zip\n"
        "   Entpacken, den Ordner \"RaidMasterUploader\" z. B. nach Dokumente legen.\n"
        "3. Die Datei uploader_config.json, die ich dir privat geschickt habe, in diesen Ordner legen.\n"
        "   Nie weitergeben – sie enthält einen geheimen Link zu unserem Discord.\n"
        "4. uploader.bat doppelklicken und das Fenster offen lassen. Fragt es nach einer Python-Installation: "
        "Y und Enter.\n"
        "5. Optional Autostart: im selben Ordner \"Autostart-einrichten.bat\" doppelklicken. Dann startet der "
        "Uploader bei jeder Anmeldung automatisch und minimiert.\n\n"
        "Kommt ein Fehler: Bild vom schwarzen Fenster schicken."
    ),
}
VORLAGEN_NAMEN = {"uploader": "Uploader-Anleitung"}


def vorlage(name: str | None) -> str:
    return VORLAGEN.get(name or "", "")


def nachricht(absender: str, text: str, gilde: str | None = None) -> str | None:
    """Fertige PN: kurzer Kopf (wer schickt sie) + Text. None, wenn leer."""
    text = (text or "").strip()
    if not text:
        return None
    kopf = f"✉️ Nachricht von **{absender}**" + (f" (Gildenleitung {gilde})" if gilde else "") + ":\n\n"
    return (kopf + text)[:2000]


_NACH_NAME = object()


def offiziere(members, ausser_id: int | None = None, rolle_id=_NACH_NAME) -> list:
    """Empfänger für /uploader an_offiziere:True (ab 1.5.135): alle Mitglieder mit der Offiziersrolle (wie is_admin),
    keine Bots, ohne den Absender, jedes Mitglied höchstens einmal, nach ID sortiert (feste Reihenfolge).
    rolle_id (SICHER1, ab 1.5.220): die ID der Offiziersrolle (offizier_rolle.rolle_id); None = keine Offiziersrolle -> niemand.
    Ohne Angabe über den Namen (nur für ältere Aufrufer/Tests)."""
    out, seen = [], set()
    for m in members or []:
        if getattr(m, "bot", False) or m.id == ausser_id or m.id in seen:
            continue
        if rolle_id is _NACH_NAME:
            treffer = any(str(getattr(r, "name", "")).lower() == "offizier" for r in getattr(m, "roles", []))
        else:
            treffer = rolle_id is not None and any(getattr(r, "id", None) == rolle_id for r in getattr(m, "roles", []))
        if treffer:
            seen.add(m.id)
            out.append(m)
    return sorted(out, key=lambda m: m.id)


def log_line(empfaenger_id: int, text: str) -> str:
    """Protokoll ohne Inhalt."""
    return f"PN an {empfaenger_id} gesendet ({len(text or '')} Zeichen)"
