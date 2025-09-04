import os, imaplib, email, csv, io, sys
from email.header import decode_header, make_header
from datetime import datetime, timezone
from pymongo import MongoClient
from dotenv import load_dotenv

def log(msg): print(f"[agent] {msg}", flush=True)

def env(name, default=None, required=False):
    v = os.getenv(name, default)
    if required and not v:
        raise RuntimeError(f"Missing env var: {name}")
    return v

def decode_header_str(v):
    if not v: return ""
    try:
        return str(make_header(decode_header(v)))
    except Exception:
        return str(v)

def decode_bytes(b: bytes) -> str:
    for enc in ("utf-8-sig", "cp1252", "utf-8"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode("utf-8", errors="replace")

def iter_csv_bytes(b: bytes):
    text = decode_bytes(b)
    # Essaye DictReader (avec en-tête). Si échec, fallback en colonnes génériques.
    try:
        reader = csv.DictReader(io.StringIO(text))
        if reader.fieldnames and all(f is not None for f in reader.fieldnames):
            for row in reader:
                yield { (k or "").strip(): (v.strip() if isinstance(v,str) else v) for k,v in row.items() }
            return
    except Exception:
        pass
    reader = csv.reader(io.StringIO(text))
    for row in reader:
        yield { f"col{i+1}": (c.strip() if isinstance(c,str) else c) for i,c in enumerate(row) }

def main():
    load_dotenv()

    # IMAP
    imap_host   = env("IMAP_HOST", required=True)
    imap_port   = int(env("IMAP_PORT", "993"))
    imap_user   = env("IMAP_USER", required=True)     # reçoit: karim.mansourim@gmail.com
    imap_pass   = env("IMAP_PASS", required=True)
    imap_folder = env("IMAP_FOLDER", "INBOX")
    sender      = env("SENDER_FILTER", required=True) # envoie:  batou59100@hotmail.fr

    # Mongo (utilisateur applicatif non-root)
    mongo_uri = f"mongodb://{env('APP_USER','app_user')}:{env('APP_PWD','app_pwd')}@localhost:27017/{env('MONGO_DB','ma_base')}"
    mongo_db  = env("MONGO_DB", required=True)
    mongo_col = env("MONGO_COLLECTION", required=True)

    coll = MongoClient(mongo_uri)[mongo_db][mongo_col]

    log("Connexion IMAP TLS…")
    M = imaplib.IMAP4_SSL(imap_host, imap_port)
    M.login(imap_user, imap_pass)

    typ, _ = M.select(imap_folder, readonly=False)
    if typ != "OK":
      raise RuntimeError(f"IMAP select échoué: {imap_folder}")

    # Non lus + From
    criteria = f'(UNSEEN FROM "{sender}")'
    typ, data = M.search(None, criteria)
    if typ != "OK":
        raise RuntimeError("IMAP search échoué")

    ids = (data[0] or b"").split()
    if not ids:
        log("Aucun mail non lu correspondant au filtre.")
        M.logout()
        return

    total = 0
    for uid in ids:
        typ, d = M.fetch(uid, "(RFC822)")
        if typ != "OK" or not d or d[0] is None:
            log(f"{uid.decode()}: fetch vide")
            continue

        msg = email.message_from_bytes(d[0][1])
        subject = decode_header_str(msg.get("Subject"))
        date_hdr = decode_header_str(msg.get("Date"))
        message_id = decode_header_str(msg.get("Message-ID"))

        inserted = 0
        for part in msg.walk():
            if part.get_content_disposition() != "attachment":
                continue
            filename = decode_header_str(part.get_filename() or part.get_param('name'))
            ctype = (part.get_content_type() or "").lower()
            if not (filename.lower().endswith(".csv") or ctype in ("text/csv", "application/vnd.ms-excel")):
                continue

            payload = part.get_payload(decode=True) or b""
            for i, row in enumerate(iter_csv_bytes(payload)):
                doc = {
                    **row,
                    "_ingest": {
                        "from": sender,
                        "to": imap_user,
                        "filename": filename,
                        "message_id": message_id or f"uid-{uid.decode()}",
                        "subject": subject,
                        "date_header": date_hdr,
                        "row_index": i,
                        "received_at_utc": datetime.now(timezone.utc)
                    }
                }
                coll.insert_one(doc)
                inserted += 1

        if inserted > 0:
            M.store(uid, "+FLAGS", "\\Seen")
        log(f"UID {uid.decode()}: {inserted} documents insérés.")
        total += inserted

    M.close()
    M.logout()
    log(f"Total insérés: {total}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"ERREUR: {e}")
        sys.exit(1)
