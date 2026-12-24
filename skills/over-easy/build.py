#!/usr/bin/env python3
"""Over Easy: turn a small JSON file into a storybook. One or two sentences on a page, tap, turn.

    python3 build.py story.json           opens the story, waits, then prints the answers
    python3 build.py story.json --file    makes story.html instead, with a button that copies the answers

Needs Python 3.8 or newer and nothing else. The JSON format is in SKILL.md.
"""
import base64
import json
import mimetypes
import secrets
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
LONGEST = 130        # letters on one page. More than this stops being easy.
WAIT = 2 * 60 * 60   # seconds to keep the story open before giving up


class Oops(Exception):
    """Something in the story needs fixing. The message says what."""


def short(text, where, limit=LONGEST):
    if not isinstance(text, str) or not text.strip():
        raise Oops(f"{where} needs some words.")
    if len(text) > limit:
        raise Oops(f"{where} is {len(text)} letters. Keep it under {limit}, or split it into two pages.")
    return text.strip()


def picture(folder, image, where):
    if not isinstance(image, dict) or not image.get("src") or not image.get("alt"):
        raise Oops(f"{where}: a picture needs a src and an alt (what the picture shows, in words).")
    path = (folder / image["src"]).resolve()
    kind = mimetypes.guess_type(path.name)[0] or ""
    if not path.is_file():
        raise Oops(f"{where}: can't find the picture {image['src']}")
    if not kind.startswith("image/"):
        raise Oops(f"{where}: {image['src']} isn't a picture")
    return {"src": f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}", "alt": image["alt"]}


def option(raw, where):
    if not isinstance(raw, dict):
        raise Oops(f"{where} should look like {{\"text\": \"Yes\"}}.")
    done = {"text": short(raw.get("text"), where, 32), "pick": bool(raw.get("pick")), "emoji": str(raw.get("emoji", ""))}
    if raw.get("small"):
        done["small"] = short(raw["small"], f"{where}, small", 40)
    if raw.get("then"):
        done["then"] = short(raw["then"], f"{where}, then")
    return done


def read_story(data, folder):
    if not isinstance(data, dict) or not data.get("title") or not isinstance(data.get("pages"), list) or not data["pages"]:
        raise Oops("The story needs a title and at least one page.")
    pages = []
    for i, raw in enumerate(data["pages"], 1):
        where = f"Page {i}"
        if not isinstance(raw, dict):
            raise Oops(f"{where} should look like {{\"say\": \"One sentence.\"}}.")
        page = {"say": short(raw.get("say"), where), "emoji": str(raw.get("emoji", ""))}
        if raw.get("image"):
            page["image"] = picture(folder, raw["image"], where)
        if "options" in raw:
            options = raw["options"]
            if not isinstance(options, list) or not 2 <= len(options) <= 4:
                raise Oops(f"{where}: give 2 to 4 options.")
            page["options"] = [option(o, f"{where}, option {n}") for n, o in enumerate(options, 1)]
            if sum(o["pick"] for o in page["options"]) > 1:
                raise Oops(f"{where}: only one option can be the pick.")
        pages.append(page)
    return {"title": short(data["title"], "The title", 60), "pages": pages,
            "end": short(data.get("end", "That's everything. Ready?"), "The end")}


def render(story, live):
    data = json.dumps({**story, "live": live}, ensure_ascii=False).replace("<", "\\u003c")
    return (HERE / "page.html").read_text(encoding="utf-8").replace("/*STORY*/null", data, 1)


def as_text(story, picks):
    """picks: one entry per question, the number of the option they tapped, or None for "I don't know yet"."""
    questions = [p for p in story["pages"] if "options" in p]
    if not isinstance(picks, list) or len(picks) != len(questions):
        raise ValueError("wrong number of answers")
    lines = []
    for n, (page, pick) in enumerate(zip(questions, picks), 1):
        if pick is None:
            said = "I don't know yet"
        elif type(pick) is int and 0 <= pick < len(page["options"]):
            chosen = page["options"][pick]
            said = chosen["text"] + (f" ({chosen['small']})" if chosen.get("small") else "")
        else:
            raise ValueError("not one of the options")
        lines.append(f"{n}. {page['say']} -> {said}")
    return "\n".join(lines) or "They read the whole story."


def tell(story, wait=WAIT, open_page=webbrowser.open):
    """Show the story on this computer only, and wait for the answers. Returns them, or None if nobody finished."""
    key, finished, result = secrets.token_urlsafe(16), threading.Event(), {}
    page = render(story, live=True).encode()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, body=b"", kind="text/plain"):
            self.send_response(code)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.reply(200, page, "text/html") if self.path == f"/{key}" else self.reply(404)

        def do_POST(self):
            size = int(self.headers.get("Content-Length") or 0)
            if self.path != f"/{key}" or not 0 < size < 10_000:
                return self.reply(404)
            try:
                result["text"] = as_text(story, json.loads(self.rfile.read(size)))
            except ValueError:
                return self.reply(400)
            self.reply(200, b"ok")
            finished.set()

        def log_message(self, *_):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    link = f"http://127.0.0.1:{server.server_port}/{key}"
    print(f"The story is open at {link}", flush=True)
    open_page(link)
    try:
        finished.wait(wait)
    finally:
        server.shutdown()
        server.server_close()
    return result.get("text")


def main(args):
    files = [a for a in args if not a.startswith("--")]
    if len(files) != 1 or set(args) - set(files) - {"--file"}:
        print(__doc__)
        return 2
    source = Path(files[0]).resolve()
    try:
        story = read_story(json.loads(source.read_text(encoding="utf-8")), source.parent)
    except FileNotFoundError:
        print(f"Can't find {source}")
        return 1
    except json.JSONDecodeError as problem:
        print(f"{source.name} has a typo on line {problem.lineno}: {problem.msg}")
        return 1
    except Oops as problem:
        print(problem)
        return 1
    if "--file" in args:
        out = source.with_suffix(".html")
        out.write_text(render(story, live=False), encoding="utf-8")
        print(out)
        return 0
    answers = tell(story)
    if answers is None:
        print("Nobody finished the story, so there are no answers.")
        return 1
    print(f"\nTheir answers:\n{answers}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
