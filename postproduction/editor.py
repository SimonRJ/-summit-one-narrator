"""Run the editor on loopback. This program cannot approve a release or change a sitting."""
import argparse, csv, hashlib, json, os, re, secrets, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://simonrj.github.io/-summit-one-narrator/"
RELEASES = "https://github.com/SimonRJ/-summit-one-narrator/releases/download/"
BUCKET = "summit-one-challenge-review"

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def catalogue(private=None):
    lesson = read(ROOT/"data/recorded-studies.json")
    guides = {**lesson["lessons"], **read(ROOT/"data/published-lesson-films.json")["lessons"]}
    lib = read(ROOT/"review/lesson-library-20261213.json")
    entries = {}
    with (ROOT/"review/public-film-checks-20261213.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            k = row["id"]
            if row["group"] == "Introduction":
                g = guides[k]
                remote = (g.get("release") or lesson["release"]) + g.get("fileStem", k) + ".mp4"
            else:
                g = lib["welcome"] if k=="welcome" else lib["companions"][k]
                remote = SITE + g["path"]
            if g["sha256"] != row["sha256"] or not remote.startswith((SITE, RELEASES)):
                raise ValueError("Reconcile the current public edition for " + k)
            entries[k] = dict(id=k, title=row["film_title"], group=row["group"], sha256=g["sha256"],
                              note=row["listening_note"], remote=remote)
    if len(entries)!=215:
        raise ValueError("Unexpected public list")
    if private is not None:
        for item in private:
            k, sha = item["id"], item["sha256"]
            if not re.fullmatch(r"A\d{3}|[KN][0-9.]+", k) or k in entries:
                raise ValueError("Invalid or duplicate private film")
            hist = k.startswith("A")
            entries[k] = dict(id=k, title="Historical challenge" if hist else "Original challenge",
                              group="Historical" if hist else "Original", sha256=sha,
                              note="Private review only. " + item["status"].replace("_"," ").capitalize() + ".",
                              remote="/storage/v1/object/" + BUCKET + "/" + k + "/" + sha + ".mp4")
        if len(entries)!=398 or sum(e["group"]=="Historical" for e in entries.values())!=152:
            raise ValueError("Expected 152 historical and 31 original editions")
    hashes = {e["sha256"] for e in entries.values()}
    if len(hashes)!=len(entries) or not all(re.fullmatch("[a-f0-9]{64}", h) for h in hashes):
        raise ValueError("Duplicate or malformed editions")
    return entries

def media(entry, local, private_access):
    k, remote = entry["id"], entry["remote"]
    path = local.get(k)
    if path and Path(path).is_file() and Path(path).suffix.lower()==".mp4":
        data = Path(path).read_bytes()
    elif remote.startswith("/storage/"):
        if private_access is None:
            raise ValueError("Private file unavailable")
        data = private_access(remote, raw=True)
    else:
        with urlopen(remote, timeout=90) as resp:
            data = resp.read()
    if hashlib.sha256(data).hexdigest()!=entry["sha256"]:
        raise ValueError("Edition mismatch")
    return data

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--private-index", type=Path, help="Author-only JSON from review/editor_index.sql")
    cli.add_argument("--local", type=Path, help="JSON object mapping film IDs to local MP4 paths")
    cli.add_argument("--records", type=Path, required=True, help="Private decision log outside the site")
    cli.add_argument("--previews",type=Path,help="Review the three edited companions in place of their published versions")
    cli.add_argument("--no-browser",action="store_true")
    args=cli.parse_args()
    records=args.records.resolve()
    if records.is_relative_to(ROOT) or records.suffix!=".jsonl":
        cli.error("Choose a private .jsonl file outside the repository")
    entries=catalogue(read(args.private_index) if args.private_index else None)
    local=read(args.local) if args.local else {}
    if args.previews:
        expected=read(ROOT/"review/companion-previews-20261214.json")
        for k,info in expected.items():
            if entries[k]["sha256"]!=info["original"]:
                raise ValueError("Changed source "+k)
            local[k]=str(args.previews/(k+".mp4"))
            if not Path(local[k]).is_file():
                raise ValueError("Missing preview "+k)
            entries[k].update(sha256=info["preview"],note="PREVIEW • "+info["check"])
    access=None
    if args.private_index and os.environ.get("SUPABASE_SERVICE_ROLE_KEY"):
        if not os.environ.get("RUNNER_TEMP"):
            raise RuntimeError("Use the existing private production environment or local MP4s")
        from history_studio import access
    saved={}
    if records.exists():
        for line in records.read_text(encoding="utf8").splitlines():
            r=json.loads(line)
            if r.get("format")!="summit-editor-v1":
                raise ValueError("Unknown log file")
            if entries.get(r["id"],{}).get("sha256")==r["sha256"]:
                saved[r["id"]]=r
    else:
        records.touch(mode=0o600,exist_ok=False)
    token="/"+secrets.token_urlsafe(32)+"/"
    host=""
    session={}
    class Desk(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass
        def reply(self,code,data=b"",mime="text/plain"):
            self.send_response(code)
            self.send_header("Content-Type",mime)
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'none'; media-src blob:; script-src 'self'; connect-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(data)
        def send_json(self,data):
            self.reply(200,json.dumps(data).encode(),"application/json")
        def allowed(self):
            return self.headers.get("Host")==host and self.path.startswith(token)
        def do_GET(self):
            if not self.allowed():
                return self.reply(404)
            route=self.path[len(token):]
            if route in ("","desk.js"):
                page=ROOT/"postproduction"/("editor.html" if not route else "editor.js")
                return self.reply(200,page.read_bytes(),"text/html; charset=utf-8" if not route else "text/javascript; charset=utf-8")
            if route=="queue":
                return self.send_json(dict(rows=[{k:v for k,v in item.items() if k!="remote"} for item in entries.values()],saved=saved))
            if route.startswith("film/") and route[5:] in entries:
                e=entries[route[5:]]
                session.clear()
                session.update(id=e["id"])
                try:
                    data=media(e,local,access)
                except Exception:
                    return self.reply(409)
                if session.get("id")!=e["id"]:
                    return self.reply(409)
                session.update(issued=time.monotonic())
                return self.reply(200,data,"video/mp4")
            self.reply(404)
        def do_POST(self):
            if not self.allowed() or self.path!=token+"record" or self.headers.get("Origin")!="http://"+host:
                return self.reply(403)
            try:
                length=int(self.headers["Content-Length"])
                if not 0<length<16000:
                    raise ValueError()
                note=json.loads(self.rfile.read(length))
                k=note["id"]
                if "issued" not in session or k!=session.get("id") or entries[k]["sha256"]!=note["sha256"]:
                    raise ValueError()
                choice=note["decision"]
                if choice not in ("revision","accepted") or not note["editor"].strip() or not note["notes"].strip():
                    raise ValueError()
                duration=float(note["duration"])
                elapsed=float(note["elapsed"])
                if choice=="accepted" and not (note.get("attest") is True and 1<duration<900
                    and duration-.4<=elapsed<=duration+2 and time.monotonic()-session["issued"]>=duration-.4):
                    raise ValueError()
                receipt=dict(format="summit-editor-v1",id=k,sha256=entries[k]["sha256"],editor=note["editor"].strip(),
                    decision=choice,notes=note["notes"].strip(),duration=duration,elapsed=elapsed,attest=choice=="accepted",
                    time=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()))
                with records.open("a",encoding="utf8") as f:
                    f.write(json.dumps(receipt,allow_nan=False)+"\n")
                saved[k]=receipt
                session.clear()
                self.send_json(receipt)
            except (KeyError,ValueError,TypeError,AttributeError,OSError):
                self.reply(400)
    with ThreadingHTTPServer(("127.0.0.1",0),Desk) as server:
        host="127.0.0.1:"+str(server.server_port)
        url="http://"+host+token
        print(url,flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        server.serve_forever()

if __name__=="__main__":
    main()
