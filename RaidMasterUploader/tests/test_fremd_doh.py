"""UP-FREMD-DOH (2.3.36, Entscheid des Nutzers 03.12. 16:47): Swisscom leitet api.ahledger.com auf eine eigene Adresse um (Reset).
Bei Abbruch NUR für api.ahledger.com die Adresse über DNS-over-HTTPS holen und direkt verbinden – mit echtem Namen (SNI/Host) und
Zertifikatsprüfung. Echte TLS-Verbindungen gegen einen lokalen Server mit eigener Zertifizierungsstelle; Gegenprobe = Verhalten 2.3.35."""
from __future__ import annotations

import http.server
import os
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import fremd  # noqa: E402

NOW = 1796600000
TABLE = b"AHL1|forever/pvp/horde/eu|1796599700|1\n2589:30:28:22760:29:31:20:40:306560\n"


def openssl(*args, cwd):
    subprocess.run(["openssl", *args], cwd=cwd, check=True, capture_output=True)


class EchtesTLS(unittest.TestCase):
    """get_via_ip gegen einen lokalen HTTPS-Server: richtiges Zertifikat -> 200; fremder Name / unbekannte Stelle -> Abbruch."""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("openssl"):
            raise unittest.SkipTest("openssl fehlt")
        cls.tmp = tempfile.mkdtemp()
        d = cls.tmp
        openssl("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", "ca.key", "-out", "ca.pem", "-days", "2",
                "-subj", "/CN=Test-CA", "-addext", "basicConstraints=critical,CA:TRUE",
                "-addext", "keyUsage=critical,keyCertSign,cRLSign", "-addext", "subjectKeyIdentifier=hash", cwd=d)
        for name, cn in (("ok", "api.ahledger.com"), ("fremd", "discord.com")):
            openssl("req", "-newkey", "rsa:2048", "-nodes", "-keyout", f"{name}.key", "-out", f"{name}.csr", "-subj", f"/CN={cn}", cwd=d)
            with open(os.path.join(d, f"{name}.ext"), "w") as f:
                f.write(f"subjectAltName=DNS:{cn}\nauthorityKeyIdentifier=keyid\nkeyUsage=critical,digitalSignature,keyEncipherment\n"
                        "extendedKeyUsage=serverAuth\n")
            openssl("x509", "-req", "-in", f"{name}.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-CAcreateserial", "-out", f"{name}.pem",
                    "-days", "2", "-extfile", f"{name}.ext", cwd=d)
        cls.servers = {}
        for name in ("ok", "fremd"):
            seen = []

            class H(http.server.BaseHTTPRequestHandler):
                def do_GET(self, seen=seen):
                    seen.append((self.path, self.headers.get("Host"), self.headers.get("User-Agent")))
                    self.send_response(200)
                    self.send_header("ETag", '"e1"')
                    self.end_headers()
                    self.wfile.write(TABLE)

                def log_message(self, *a):
                    pass
            srv = http.server.HTTPServer(("127.0.0.1", 0), H)
            sctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            sctx.load_cert_chain(os.path.join(d, f"{name}.pem"), os.path.join(d, f"{name}.key"))
            srv.socket = sctx.wrap_socket(srv.socket, server_side=True)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            cls.servers[name] = (srv, seen)

    @classmethod
    def tearDownClass(cls):
        for srv, _s in cls.servers.values():
            srv.shutdown()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def ctx(self):
        c = ssl.create_default_context(cafile=os.path.join(self.tmp, "ca.pem"))
        return c

    def get(self, name, ctx):
        srv, _ = self.servers[name]
        return fremd.get_via_ip(fremd.URL, {"User-Agent": "RaidMasterUploader/2.3.36 (AHSentinel)"}, "127.0.0.1", ctx,
                                timeout=10, port=srv.server_address[1])

    def test_richtiges_zertifikat(self):
        st, h, body = self.get("ok", self.ctx())
        self.assertEqual((st, body), (200, TABLE))
        path, host, ua = self.servers["ok"][1][-1]
        self.assertEqual(path, "/v1/pricetable/forever.pvp.horde.eu")
        self.assertEqual(host, "api.ahledger.com")                      # echter Name im Host-Kopf
        self.assertEqual(ua, "RaidMasterUploader/2.3.36 (AHSentinel)")

    def test_fremder_name_bricht_ab(self):
        with self.assertRaises(ssl.SSLCertVerificationError):
            self.get("fremd", self.ctx())                               # Zertifikat für discord.com statt api.ahledger.com
        self.assertEqual(self.servers["fremd"][1], [])                  # keine Anfrage gesendet

    def test_unbekannte_stelle_bricht_ab(self):
        with self.assertRaises(ssl.SSLCertVerificationError):
            self.get("ok", ssl.create_default_context())                # Test-CA nicht vertraut -> wie eine Sperrseite

    def test_pruefung_abschalten_verboten(self):
        c = self.ctx()
        c.check_hostname = False
        with self.assertRaises(ssl.SSLError):
            self.get("ok", c)
        c.verify_mode = ssl.CERT_NONE
        with self.assertRaises(ssl.SSLError):
            self.get("ok", c)

    def test_doh_get_nur_ahledger(self):
        with self.assertRaises(ValueError):
            fremd.doh_get("https://discord.com/x", {}, resolve=lambda h: ["127.0.0.1"])


class DohAuflösen(unittest.TestCase):
    def test_erste_quelle_dann_zweite(self):
        import json
        calls = []

        def opener(req):
            calls.append(req.full_url)
            if "cloudflare" in req.full_url:
                raise urllib.error.URLError("weg")
            return json.dumps({"Answer": [{"type": 5, "data": "x.ondigitalocean.app."},
                                          {"type": 1, "data": "162.159.140.98"}]}).encode()
        self.assertEqual(fremd.doh_resolve("api.ahledger.com", opener=opener), ["162.159.140.98"])
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0], "https://cloudflare-dns.com/dns-query?name=api.ahledger.com&type=A")

    def test_keine_quelle(self):
        def opener(req):
            raise urllib.error.URLError("weg")
        with self.assertRaises(OSError) as cm:
            fremd.doh_resolve("api.ahledger.com", opener=opener)
        self.assertIn("DNS-over-HTTPS nicht erreichbar", str(cm.exception))


class Ablauf(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.adir = os.path.join(self.tmp, "AddOns")
        os.makedirs(self.adir)
        self.clock = [float(NOW)]
        self.sys_calls, self.doh_calls, self.logs = [], [], []
        self.sys_mode, self.doh_mode = "reset", "ok"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def system(self, url, headers):
        self.sys_calls.append(self.clock[0])
        if self.sys_mode == "reset":
            raise urllib.error.URLError(ConnectionResetError(10054, "reset"))
        if self.sys_mode == "dns":
            raise urllib.error.URLError(socket.gaierror(11001, "getaddrinfo failed"))
        return 200, {"ETag": '"e1"'}, TABLE

    def dohf(self, url, headers):
        self.doh_calls.append((self.clock[0], dict(headers)))
        if self.doh_mode == "weg":
            raise OSError("DNS-over-HTTPS nicht erreichbar (URLError: weg)")
        if self.doh_mode == "zert":
            raise ssl.SSLCertVerificationError(1, "certificate verify failed: Hostname mismatch")
        return 200, {"ETag": '"e1"'}, TABLE, "162.159.140.98"

    def make(self, doh=True):
        st = {}
        f = fremd.Fremd({"fremdpreise": True}, st, lambda: None, self.logs.append, "2.3.36", self.adir, None, get=self.system,
                        clock=lambda: self.clock[0], doh=self.dohf if doh else None)
        return f, st

    def test_umleitung_dann_doh(self):
        f, st = self.make()
        self.assertEqual(f.tick(), "ok")
        self.assertEqual((len(self.sys_calls), len(self.doh_calls)), (1, 1))
        self.assertEqual(self.doh_calls[0][1]["User-Agent"], "RaidMasterUploader/2.3.36 (AHSentinel)")   # Abruf-Regeln unverändert
        self.assertIn("Namensdienst des Netzes leitet AHledger um – über öffentlichen Namensdienst abgerufen",
                      " ".join(self.logs))
        self.assertEqual(st["daten"]["fremd_status"]["weg"], "doh")
        self.assertEqual(st["fremd"]["doh_bis"], NOW + fremd.DOH_KEEP)
        self.assertTrue(os.path.isfile(os.path.join(self.adir, fremd.ADDON, fremd.LUA)))
        # nächste Stunde: direkt DoH (gemerkt), System-DNS nicht nochmal
        self.clock[0] += 3600
        self.assertEqual(f.tick(), "ok")
        self.assertEqual((len(self.sys_calls), len(self.doh_calls)), (1, 2))
        self.assertEqual(self.doh_calls[1][1].get("If-None-Match"), '"e1"')
        # nach 24 Std. wieder zuerst System-DNS
        self.clock[0] = NOW + fremd.DOH_KEEP + 1
        self.sys_mode = "ok"
        self.assertEqual(f.tick(), "ok")
        self.assertEqual((len(self.sys_calls), len(self.doh_calls)), (2, 2))
        self.assertEqual(st["daten"]["fremd_status"]["weg"], "system")

    def test_doh_weg_kein_zweiter_versuch(self):
        self.doh_mode = "weg"
        f, st = self.make()
        self.assertEqual(f.tick(), "netz")
        self.assertEqual((len(self.sys_calls), len(self.doh_calls)), (1, 1))
        self.assertEqual(st["daten"]["fremd_status"]["weg"], "system+doh")
        self.assertIn("DNS-over-HTTPS nicht erreichbar", st["fremd"]["doh_fehler"])
        for _ in range(59):
            self.clock[0] += 60
            self.assertIsNone(f.tick())                              # keine Häufung in derselben Stunde
        self.assertEqual((len(self.sys_calls), len(self.doh_calls)), (1, 1))

    def test_falsches_zertifikat_bricht_ab(self):
        self.doh_mode = "zert"
        f, st = self.make()
        self.assertEqual(f.tick(), "netz")
        self.assertNotIn("doh_bis", st["fremd"])
        self.assertFalse(os.path.exists(os.path.join(self.adir, fremd.ADDON)))   # nichts ohne Prüfung geschrieben

    def test_normaler_dns_unveraendert(self):
        self.sys_mode = "ok"
        f, st = self.make()
        self.assertEqual(f.tick(), "ok")
        self.assertEqual((len(self.sys_calls), len(self.doh_calls)), (1, 0))
        self.assertEqual(st["daten"]["fremd_status"]["weg"], "system")

    def test_kein_netz_kein_doh(self):
        self.sys_mode = "dns"
        f, st = self.make()
        self.assertEqual(f.tick(), "netz")
        self.assertEqual(len(self.doh_calls), 0)                       # Name unbekannt = kein Netz, keine Umleitung

    def test_gegenprobe_235(self):
        f, st = self.make(doh=False)                                    # wie 2.3.35: kein DoH
        self.assertEqual(f.tick(), "netz")
        self.assertEqual(len(self.doh_calls), 0)
        self.assertIn("AHledger setzt die Verbindung aus diesem Netz zurück", " ".join(self.logs))

    def test_uploader_verdrahtet(self):
        src = open(os.path.join(HERE, "uploader.py"), encoding="utf-8").read()
        self.assertIn("doh=lambda url, headers: fremd.doh_get(url, headers, ctx_factory=daten.ssl_context)", src)
        self.assertIn("Teilen eingeschaltet (eigene Rechner-Nr.", src)


if __name__ == "__main__":
    unittest.main()
