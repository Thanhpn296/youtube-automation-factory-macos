"""Interactive multi-threaded Chrome preview server with synced audio_mix.wav.

Usage:
  python preview.py <project_dir> [--port 8766] [--no-browser]
"""
import argparse
import functools
import http.server
import json
import os
import webbrowser


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class ThreadingServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    ep = os.path.join(proj, "episode.json")
    if os.path.exists(ep):
        spec = json.load(open(ep, encoding="utf-8"))
        with open(os.path.join(proj, "episode_data.js"), "w", encoding="utf-8") as f:
            f.write("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\n")

    handler = functools.partial(QuietHandler, directory=proj)
    srv = ThreadingServer(("127.0.0.1", a.port), handler)
    url = f"http://127.0.0.1:{a.port}/index.html?preview=1"
    print(f"Cái Bát Docu Preview running at {url}  (Ctrl+C to stop)", flush=True)
    if not a.no_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped preview server.")
        srv.server_close()


if __name__ == "__main__":
    main()
