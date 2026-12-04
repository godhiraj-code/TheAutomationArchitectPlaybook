"""Run the demo app on its own: python -m demo_app --port 8000"""

import argparse
import time

from demo_app.server import start_server


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the lab demo app")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    server = start_server(host=args.host, port=args.port)
    print(f"Demo app running at {server.base_url}  (press Ctrl+C to stop)")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        server.stop()


if __name__ == "__main__":
    main()
