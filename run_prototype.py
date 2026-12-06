"""One-command launcher for the PulseLink 360 full-stack system."""

from __future__ import annotations

import argparse
import threading
import webbrowser

from backend.server import DEFAULT_DB_PATH, PulseLinkStore, make_handler, start_escalation_worker
from http.server import ThreadingHTTPServer


def main() -> None:
    parser = argparse.ArgumentParser(description="Launch PulseLink 360 Dashboard, 3D CAD Viewer & Edge Twin")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--ack-timeout", type=int, default=60)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    store = PulseLinkStore(DEFAULT_DB_PATH, ack_timeout_s=args.ack_timeout)
    stop_event = threading.Event()
    start_escalation_worker(store, stop_event)

    httpd = ThreadingHTTPServer((args.host, args.port), make_handler(store))
    base = f"http://{args.host}:{args.port}"
    print("============================================================")
    print(" PulseLink 360 Full-Stack Prototype (VK26-IITI-HT-0378)")
    print(f"  Caregiver & ER Dashboard : {base}/")
    print(f"  3D CAD Exploded Viewer   : {base}/3d")
    print(f"  Wearable Edge Simulator  : {base}/simulator")
    print("============================================================")

    if not args.no_browser:
        threading.Timer(0.8, lambda: webbrowser.open(base)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping PulseLink 360...")
    finally:
        stop_event.set()
        httpd.server_close()
        store.close()


if __name__ == "__main__":
    main()
