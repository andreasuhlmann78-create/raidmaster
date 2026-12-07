"""
RaidMaster-Bot – Selbst-Update.

Neue Versionen kommen aus einem GitHub-Repository (automatisch) oder als ZIP über /update.
Aufbau des Repositorys bzw. der ZIP:

    RaidMasterBot/   (bot.py, raidmaster_data.py, ...)
    RaidMaster/      (das Addon mit RaidMaster.toc)   – optional

Ablauf: ZIP entpacken -> prüfen (alle .py-Dateien müssen sich übersetzen lassen) -> aktuelle Dateien
sichern -> neue Dateien kopieren -> Addon-ZIP für #raid-addon bauen -> Bot mit Code 42 beenden.
Addon-Prüfung: Jede NEUE Addon-ZIP (download/, ZIP-Anhänge in announce/, die gebaute RaidMaster-ZIP) wird mit
addon-check/addon_check.py aus derselben Repo-ZIP geprüft. Hat sie Fehler, wird sie NICHT übernommen (also auch
nicht in Discord gepostet) – bei Ankündigungen samt Text und allen Anhängen. Steht in result["rejected"].
launcher.py startet den Bot neu und stellt die Sicherung wieder her, falls die neue Version abstürzt.
config.json, data/, addon/ und backup/ werden nie überschrieben.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import py_compile
import re
import shutil
import tempfile
import time
import zipfile

RESTART_CODE = 42
KEEP = {"config.json", "data", "addon", "backup", "update", "venv", ".venv", "logs", "__pycache__", ".git"}
REQUIRED = ("bot.py", "raidmaster_data.py", "server_setup.py", "updater.py", "launcher.py")
USER_AGENT = "RaidMasterBot-Updater (https://github.com, 1.0)"


class UpdateError(Exception):
    pass


def update_dir(base: str) -> str:
    return os.path.join(base, "update")


def pending_path(base: str) -> str:
    return os.path.join(update_dir(base), "pending.json")


def failed_path(base: str) -> str:
    return os.path.join(update_dir(base), "failed.json")


def read_json(path: str) -> dict | None:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def write_json(path: str, data: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def bot_version(base: str) -> str:
    try:
        with open(os.path.join(base, "VERSION"), "r", encoding="utf-8") as f:
            return f.read().strip() or "?"
    except OSError:
        return "?"


def toc_version(addon_dir: str) -> str | None:
    toc = os.path.join(addon_dir, "RaidMaster.toc")
    try:
        with open(toc, "r", encoding="utf-8-sig") as f:
            for line in f:
                m = re.match(r"##\s*Version:\s*([\d.]+)", line)
                if m:
                    return m.group(1)
    except OSError:
        pass
    return None


# ---------------------------------------------------------------------------
# ZIP prüfen
# ---------------------------------------------------------------------------

# DC-UPL1 (ab 1.5.202): Das Repo ist durch announce/*.zip auf ~900 MB gewachsen (319 ZIPs, 755 MB, nie gelöscht – Entscheid
# 23.11.). Bis 1.5.201 lud jeder Update-Lauf die ganze Repo-ZIP in den Speicher und entpackte alles: belegt am 27.11. 19:26–19:27 UTC
# mit ps: bot.py 68 MB -> 338 -> 738 -> 1720 MB (85 % von 2 GB) ~1 Min. nach dem Start -> Server hängt (SSH ohne Antwort, DNS-Fehler,
# "Die Anwendung reagiert nicht"). Darum: Download auf die Platte (github_zip_to_file) und nur Nötiges entpacken.
SKIP_TOP = ("testberichte", "berichte", "auftraege")   # nur Repo-Geschichte/Berichte – braucht der Bot nicht


def _skip_member(name: str, base: str | None) -> str:
    """"" = entpacken; "weg" = gar nicht; "da" = Anhang in announce/, der auf dem Server schon gleich gross liegt."""
    parts = name.split("/")
    rel = parts[1:] if len(parts) > 1 else parts            # GitHub-ZIP: <repo>-<sha>/...
    if rel and rel[0] in SKIP_TOP:
        return "weg"
    return ""


def _safe_extract(zf: zipfile.ZipFile, target: str, base: str | None = None) -> set[str]:
    """Entpackt sicher (kein Pfad ausserhalb). Ab 1.5.202: Berichte/Geschichte werden übersprungen; Anhänge in announce/
    (nicht .md), die auf dem Server schon mit gleicher Grösse liegen, werden nur als leere Platzhalter angelegt (der Name bleibt
    für die Liste der Ankündigungen erhalten) und nicht wieder kopiert. Liefert die Namen dieser Platzhalter."""
    root = os.path.realpath(target)
    for member in zf.infolist():
        dest = os.path.realpath(os.path.join(target, member.filename))
        if not (dest == root or dest.startswith(root + os.sep)):
            raise UpdateError(f"Ungültiger Pfad in der ZIP: {member.filename}")
    placeholders = set()
    for member in zf.infolist():
        if _skip_member(member.filename, base) == "weg":
            continue
        parts = member.filename.rstrip("/").split("/")
        fn = parts[-1]
        if (base and not member.is_dir() and len(parts) >= 2 and parts[-2] == "announce"
                and not fn.lower().endswith(".md")):
            have = os.path.join(base, "announce", fn)
            if os.path.isfile(have) and os.path.getsize(have) == member.file_size:
                dest = os.path.join(target, member.filename)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                open(dest, "wb").close()
                placeholders.add(fn)
                continue
        zf.extract(member, target)
    return placeholders


def find_roots(folder: str) -> tuple[str | None, str | None]:
    """Sucht den Bot-Ordner (mit bot.py) und den Addon-Ordner (mit RaidMaster.toc)."""
    bot_dir = addon_dir = None
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__", ".git", "data", "venv", ".venv")]
        if bot_dir is None and "bot.py" in filenames and "raidmaster_data.py" in filenames:
            bot_dir = dirpath
        if addon_dir is None and "RaidMaster.toc" in filenames:
            addon_dir = dirpath
    return bot_dir, addon_dir


def validate_bot_dir(bot_dir: str):
    missing = [f for f in REQUIRED if not os.path.isfile(os.path.join(bot_dir, f))]
    if missing:
        raise UpdateError("In der neuen Version fehlen Dateien: " + ", ".join(missing))
    out = tempfile.mkdtemp(prefix="rm-check-")
    try:
        for name in os.listdir(bot_dir):
            if name.endswith(".py"):
                try:
                    py_compile.compile(os.path.join(bot_dir, name), doraise=True, cfile=os.path.join(out, name + "c"))
                except py_compile.PyCompileError as e:
                    raise UpdateError(f"Fehler in {name}: {e.msg.strip()[:300]}")
    finally:
        shutil.rmtree(out, ignore_errors=True)


# ---------------------------------------------------------------------------
# Installieren / Zurücksetzen
# ---------------------------------------------------------------------------

def _bot_files(base: str) -> list[str]:
    return [n for n in os.listdir(base) if n not in KEEP and not n.startswith(".")]


# B2 (gemessen 07.12.2026): jede Code-Sicherung kopierte announce/ mit (2,4 GB) -> 5 Sicherungen = 9,3 GB. announce/ ist kein Code: Es kommt mit
# jedem Update aus dem Repo und wird beim Zurückspielen nicht gebraucht. Darum nicht sichern und beim Zurückspielen nicht löschen (ab Bot 1.5.209).
BACKUP_SKIP = {"announce", "announce_entfernt"}


def backup_current(base: str) -> str:
    stamp = time.strftime("%Y%m%d-%H%M%S")
    target = os.path.join(base, "backup", "code-" + stamp)
    os.makedirs(target, exist_ok=True)
    for name in _bot_files(base):
        if name in BACKUP_SKIP:
            continue
        src = os.path.join(base, name)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(target, name))
        else:
            shutil.copy2(src, os.path.join(target, name))
    # nur die letzten 5 Sicherungen behalten
    folder = os.path.join(base, "backup")
    old = sorted(d for d in os.listdir(folder) if d.startswith("code-"))
    for d in old[:-5]:
        shutil.rmtree(os.path.join(folder, d), ignore_errors=True)
    return target


def _same_tree(a: str, b: str) -> bool:
    """Gleicher Inhalt zweier Ordner (ohne __pycache__)? Ab Bot 1.5.108."""
    if not os.path.isdir(b):
        return False
    skip = {"__pycache__"}
    na = sorted(n for n in os.listdir(a) if n not in skip)
    nb = sorted(n for n in os.listdir(b) if n not in skip)
    if na != nb:
        return False
    for n in na:
        pa, pb = os.path.join(a, n), os.path.join(b, n)
        if os.path.isdir(pa):
            if not _same_tree(pa, pb):
                return False
        elif not os.path.isfile(pb):
            return False
        else:
            with open(pa, "rb") as fa, open(pb, "rb") as fb:
                if fa.read() != fb.read():
                    return False
    return True


def _copy_new(src_dir: str, base: str) -> list[str]:
    changed = []
    for name in os.listdir(src_dir):
        if name in KEEP or name.startswith("."):
            continue
        src = os.path.join(src_dir, name)
        dst = os.path.join(base, name)
        if os.path.isdir(src):
            # bis 1.5.107 galt jeder Ordner (z. B. tests/) immer als geändert -> jedes Update startete den Bot neu,
            # und weil die Version erst nach 150 s als installiert galt, alle ~70 s wieder (Discord-Token-Reset)
            if _same_tree(src, dst):
                continue
            if os.path.isdir(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            if os.path.isfile(dst):
                with open(src, "rb") as a, open(dst, "rb") as b:
                    if a.read() == b.read():
                        continue
            shutil.copy2(src, dst)
        changed.append(name)
    return changed


def build_addon_zip(addon_dir: str, base: str) -> str | None:
    """Packt das Addon als RaidMaster-<Version>.zip in den Ordner addon/ (für #raid-addon)."""
    version = toc_version(addon_dir)
    if not version:
        return None
    out_dir = os.path.join(base, "addon")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"RaidMaster-{version}.zip")
    if os.path.isfile(out):
        return out
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(addon_dir):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in sorted(filenames):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, addon_dir)
                zf.write(full, os.path.join("RaidMaster", rel))
    return out


def load_addon_check(tmp: str, base: str):
    """Lädt addon-check/addon_check.py aus der entpackten Repo-ZIP (immer die aktuellen Regeln). None = nicht da."""
    for dirpath, _, filenames in os.walk(tmp):
        if os.path.basename(dirpath) == "addon-check" and "addon_check.py" in filenames:
            try:
                spec = importlib.util.spec_from_file_location("addon_check_bot", os.path.join(dirpath, "addon_check.py"))
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                mod.EXTRA_DIRS = [os.path.join(base, "addon"), os.path.join(base, "announce")]
                return mod
            except Exception:
                return None
    return None


def check_addon_zip(mod, path: str) -> list[str]:
    """Fehler der Addon-Prüfung (leer = in Ordnung). Stürzt die Prüfung selbst ab, wird nicht blockiert."""
    if mod is None:
        return []
    try:
        return [text for level, text in mod.check_zip(path) if level == "FEHLER"]
    except Exception as e:  # die Prüfung darf den Bot nie lahmlegen
        print(f"Addon-Prüfung für {os.path.basename(path)} fehlgeschlagen: {e}")
        return []


def announce_stem(fn: str) -> str:
    """Grundname einer Ankündigung: 'reihe-1.2.Addon.zip' / 'reihe-1.2.png' / 'reihe-1.2.md' -> 'reihe-1.2'."""
    stem = fn.rsplit(".", 1)[0]
    if fn.lower().endswith(".zip") and "." in stem and stem.rsplit(".", 1)[1].isalpha():
        stem = stem.rsplit(".", 1)[0]
    return stem


ANNOUNCE_REMOVED_DIR = "announce_entfernt"


def announce_live(files, announced, rec, series_of) -> list[str]:
    """Welche der gelöschten Ankündigungen haben noch Beiträge im Discord? (für den Schutz announce_delete_max)
    - mit gespeicherten Nachrichten (announce_msgs) -> ja
    - ohne, aber gepostet und die neueste gepostete Fassung ihrer Reihe (bzw. ohne Versionsnummer) -> ja
    - ältere Fassungen einer Reihe: deren Beiträge hat der Bot schon beim Posten der neueren ersetzt -> nein
    series_of(fn) -> (Reihe, Versions-Tupel) oder (None, None)."""
    newest = {}
    for fn in announced:
        s_, v_ = series_of(fn)
        if s_ and (s_ not in newest or v_ > newest[s_]):
            newest[s_] = v_
    live = []
    for fn in files:
        r = rec.get(fn) or {}
        if r.get("ids"):
            live.append(fn)
        elif fn in announced:
            s_, v_ = series_of(fn)
            if not s_ or newest.get(s_, v_) <= v_:
                live.append(fn)
    return live


def mirror_announce_removals(repo_files, base: str) -> list[str]:
    """Ankündigungen, die im Repo gelöscht wurden, auch auf dem Server entfernen (nur bei einem vollständigen
    GitHub-Update aufrufen). Die .md-Datei und ihre Anhänge kommen nach announce_entfernt/ – der Bot löscht
    danach seine Beiträge dazu im Discord. Liefert die entfernten .md-Dateien.
    Schutz: Hat das Repo keine oder weniger als halb so viele Ankündigungen wie der Server, passiert nichts."""
    local_dir = os.path.join(base, "announce")
    if not os.path.isdir(local_dir):
        return []
    repo_md = {fn for fn in repo_files if fn.lower().endswith(".md")}
    local_md = {fn for fn in os.listdir(local_dir) if fn.lower().endswith(".md")
                and os.path.isfile(os.path.join(local_dir, fn))}
    if not repo_md or len(repo_md) * 2 < len(local_md):
        return []
    removed = sorted(local_md - repo_md)
    if not removed:
        return []
    target = os.path.join(base, ANNOUNCE_REMOVED_DIR)
    os.makedirs(target, exist_ok=True)
    repo_all = set(repo_files)
    for fn in removed:
        stem = fn[:-3]
        for x in os.listdir(local_dir):
            # die .md selbst und Anhänge mit demselben Namen, die es im Repo auch nicht mehr gibt
            if (x == fn or x.startswith(stem + ".")) and x not in repo_all:
                shutil.move(os.path.join(local_dir, x), os.path.join(target, x))
    return removed


def cleanup_stale(base: str, max_age: float = 7200, now: float | None = None) -> tuple[int, int]:
    """DC-UPL2 (ab 1.5.203): Reste abgebrochener Updates wegräumen – update/tmp-* (Entpack-Ordner, je ~0,2–0,9 GB) und
    update/repo-*.zip (Download), wenn älter als max_age Sekunden (ein laufendes Update ist jünger). Am 27.11. lagen nach dem
    Hängen viele tmp-* mit je ~880 MB -> Platte 89 %. Liefert (Anzahl, Bytes)."""
    d = update_dir(base)
    if not os.path.isdir(d):
        return 0, 0
    now = time.time() if now is None else now
    count = size = 0
    for name in os.listdir(d):
        if not ((name.startswith("tmp-") and os.path.isdir(os.path.join(d, name)))
                or (name.startswith("repo-") and name.endswith(".zip"))):
            continue
        path = os.path.join(d, name)
        try:
            if now - os.path.getmtime(path) < max_age:
                continue
            if os.path.isdir(path):
                for root, _, files in os.walk(path):
                    for f in files:
                        try:
                            size += os.path.getsize(os.path.join(root, f))
                        except OSError:
                            pass
                shutil.rmtree(path, ignore_errors=True)
            else:
                size += os.path.getsize(path)
                os.remove(path)
            count += 1
        except OSError:
            continue
    return count, size


def install_zip(data, base: str, source: str, ref: str = "") -> dict:
    """Installiert eine Update-ZIP. Liefert Infos fürs Protokoll; wirft UpdateError bei Problemen."""
    # eigener Ordner je Durchlauf (ab Bot 1.5.100): ein zweites Update kann den Ordner des ersten nicht mehr löschen
    os.makedirs(update_dir(base), exist_ok=True)
    shutil.rmtree(os.path.join(update_dir(base), "tmp"), ignore_errors=True)     # Rest älterer Bot-Versionen
    tmp = tempfile.mkdtemp(prefix="tmp-", dir=update_dir(base))
    try:
        try:
            # ab 1.5.202: data = Pfad einer ZIP auf der Platte (GitHub) oder Bytes (Upload per Discord, klein)
            src = data if isinstance(data, str) else io.BytesIO(data)
            with zipfile.ZipFile(src) as zf:
                placeholders = _safe_extract(zf, tmp, base)
        except zipfile.BadZipFile:
            raise UpdateError("Die Datei ist keine gültige ZIP.")
        bot_dir, addon_dir = find_roots(tmp)
        if not bot_dir and not addon_dir:
            raise UpdateError("In der ZIP wurde weder der Bot (bot.py) noch das Addon (RaidMaster.toc) gefunden.")
        result = {"source": source, "ref": ref, "at": int(time.time()), "bot_changed": [], "addon_zip": None,
                  "old_version": bot_version(base), "version": bot_version(base), "requirements": False,
                  "rejected": []}
        checker = load_addon_check(tmp, base)
        result["addon_check"] = checker is not None
        # Ankündigungen (Ordner announce) übernehmen - der Bot postet jede Datei einmal
        announce_dirs = []
        for dirpath, _, filenames in os.walk(tmp):
            if os.path.basename(dirpath) == "announce":
                announce_dirs.append(filenames)
                os.makedirs(os.path.join(base, "announce"), exist_ok=True)
                # neue Addon-ZIPs als Anhang prüfen; mit Fehlern -> ganze Ankündigung zurückhalten.
                # Nur die NEUESTE ZIP je Addon: ältere liegen als Geschichte im Repo und sind längst gepostet.
                newest = {}
                if checker is not None:
                    for fn in filenames:
                        if fn.lower().endswith(".zip") and "__" in fn:
                            try:
                                addon, ver = checker.zip_name_version(type("P", (), {"stem": fn[:-4]})())
                                key = checker.version_key(addon, ver) if ver else None
                            except Exception:
                                addon, key = None, None
                            if addon and key and (addon not in newest or key > newest[addon][0]):
                                newest[addon] = (key, fn)
                latest = {fn for _, fn in newest.values()}
                blocked = set()
                for fn in filenames:
                    if fn in placeholders:
                        continue
                    if fn in latest and not os.path.isfile(os.path.join(base, "announce", fn)):
                        errors = check_addon_zip(checker, os.path.join(dirpath, fn))
                        if errors:
                            blocked.add(announce_stem(fn))
                            result["rejected"].append({"file": fn, "errors": errors})
                for fn in filenames:
                    if announce_stem(fn) in blocked or fn in placeholders:   # Platzhalter: liegt schon gleich da
                        continue
                    # Text (.md) und Anhänge dazu (Bilder, ZIP, PDF) – siehe check_announcements im Bot
                    if fn.lower().endswith((".md", ".png", ".jpg", ".jpeg", ".gif", ".zip", ".pdf", ".txt")):
                        shutil.copy2(os.path.join(dirpath, fn), os.path.join(base, "announce", fn))
        # im Repo gelöschte Ankündigungen: nur bei einem vollständigen GitHub-Update (eine von Hand eingespielte ZIP
        # kann unvollständig sein) und nur, wenn es genau einen Ordner announce gibt
        result["announce_removed"] = []
        if source == "GitHub" and len(announce_dirs) == 1:
            result["announce_removed"] = mirror_announce_removals(announce_dirs[0], base)
        # fertige Addon-ZIPs aus dem Ordner download (z. B. AHSentinel) übernehmen
        for dirpath, _, filenames in os.walk(tmp):
            if os.path.basename(dirpath) == "download":
                os.makedirs(os.path.join(base, "addon"), exist_ok=True)
                for fn in filenames:
                    if fn.lower().endswith(".zip") and "latest" not in fn.lower():
                        dst = os.path.join(base, "addon", fn)
                        uploader = fn.lower().startswith("raidmasteruploader")
                        # der Uploader hat keine Versionsnummer im Namen: immer die neueste Fassung übernehmen
                        if not os.path.isfile(dst) or uploader:
                            errors = [] if uploader else check_addon_zip(checker, os.path.join(dirpath, fn))
                            if errors:
                                result["rejected"].append({"file": fn, "errors": errors})
                                continue
                            shutil.copy2(os.path.join(dirpath, fn), dst)
        if addon_dir:
            version = toc_version(addon_dir)
            existed = bool(version) and os.path.isfile(os.path.join(base, "addon", f"RaidMaster-{version}.zip"))
            z = build_addon_zip(addon_dir, base)
            if z and not existed:
                errors = check_addon_zip(checker, z)
                if errors:
                    os.remove(z)
                    result["rejected"].append({"file": os.path.basename(z), "errors": errors})
                    z = None
            result["addon_zip"] = os.path.basename(z) if z else None
            result["addon_version"] = version if z else None
        if bot_dir:
            validate_bot_dir(bot_dir)
            req_old = _read(os.path.join(base, "requirements.txt"))
            backup = backup_current(base)
            try:
                changed = _copy_new(bot_dir, base)
            except OSError as e:
                restore(base, backup)
                raise UpdateError(f"Kopieren fehlgeschlagen ({e}) – alte Version wiederhergestellt.")
            result["bot_changed"] = changed
            result["backup"] = backup
            result["version"] = bot_version(base)
            result["requirements"] = _read(os.path.join(base, "requirements.txt")) != req_old
            if changed:
                write_json(pending_path(base), result)
        return result
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _read(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def restore(base: str, backup: str):
    """Stellt die gesicherten Bot-Dateien wieder her."""
    if not backup or not os.path.isdir(backup):
        raise UpdateError("Keine Sicherung gefunden.")
    for name in _bot_files(base):
        if name in BACKUP_SKIP and not os.path.exists(os.path.join(backup, name)):
            continue                                    # B2: announce/ nicht in der Sicherung -> den jetzigen Stand behalten
        path = os.path.join(base, name)
        if os.path.isdir(path):
            shutil.rmtree(path, ignore_errors=True)
        else:
            os.remove(path)
    for name in os.listdir(backup):
        src = os.path.join(backup, name)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(base, name))
        else:
            shutil.copy2(src, os.path.join(base, name))


def rollback_pending(base: str, reason: str) -> dict | None:
    """Vom Launcher aufgerufen, wenn die neue Version gleich nach dem Start abstürzt."""
    pending = read_json(pending_path(base))
    if not pending:
        return None
    try:
        restore(base, pending.get("backup"))
    finally:
        os.remove(pending_path(base))
    pending["reason"] = reason
    write_json(failed_path(base), pending)
    return pending


def confirm_pending(base: str) -> dict | None:
    """Neue Version läuft stabil -> Markierung entfernen. Liefert die Update-Infos."""
    pending = read_json(pending_path(base))
    if pending:
        os.remove(pending_path(base))
    return pending


def take_failed(base: str) -> dict | None:
    failed = read_json(failed_path(base))
    if failed:
        os.remove(failed_path(base))
    return failed


# ---------------------------------------------------------------------------
# GitHub
# ---------------------------------------------------------------------------

def _headers(token: str | None) -> dict:
    h = {"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT, "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


async def github_latest(session, repo: str, branch: str, token: str | None) -> dict:
    """Letzter Commit: {'sha', 'message', 'date'}"""
    url = f"https://api.github.com/repos/{repo}/commits/{branch}"
    async with session.get(url, headers=_headers(token)) as r:
        if r.status == 404:
            raise UpdateError(f"Repository {repo} (Zweig {branch}) nicht gefunden – bei privatem Repository fehlt der Token.")
        if r.status in (401, 403):
            raise UpdateError(f"GitHub verweigert den Zugriff ({r.status}) – Token prüfen.")
        if r.status != 200:
            raise UpdateError(f"GitHub antwortet mit {r.status}.")
        data = await r.json()
    commit = data.get("commit") or {}
    return {"sha": data.get("sha", ""), "message": (commit.get("message") or "").strip(),
            "date": ((commit.get("committer") or {}).get("date") or "")}


async def github_zip(session, repo: str, sha: str, token: str | None) -> bytes:
    """Nur noch für Tests/Altaufrufe: ganze ZIP in den Speicher. Der Bot nutzt github_zip_to_file (DC-UPL1)."""
    url = f"https://api.github.com/repos/{repo}/zipball/{sha}"
    async with session.get(url, headers=_headers(token)) as r:
        if r.status != 200:
            raise UpdateError(f"Download von GitHub fehlgeschlagen ({r.status}).")
        return await r.read()


async def github_zip_to_file(session, repo: str, sha: str, token: str | None, base: str) -> str:
    """DC-UPL1 (ab 1.5.202): Repo-ZIP in Stücken von 1 MB auf die Platte schreiben (Speicher bleibt klein). Liefert den Pfad;
    der Aufrufer löscht die Datei nach install_zip."""
    url = f"https://api.github.com/repos/{repo}/zipball/{sha}"
    os.makedirs(update_dir(base), exist_ok=True)
    fd, path = tempfile.mkstemp(prefix="repo-", suffix=".zip", dir=update_dir(base))
    try:
        async with session.get(url, headers=_headers(token)) as r:
            if r.status != 200:
                raise UpdateError(f"Download von GitHub fehlgeschlagen ({r.status}).")
            with os.fdopen(fd, "wb") as f:
                fd = None
                async for chunk in r.content.iter_chunked(1 << 20):
                    f.write(chunk)
        return path
    except BaseException:
        if fd is not None:
            os.close(fd)
        try:
            os.remove(path)
        except OSError:
            pass
        raise
