import argparse
from .server import serve

def main():
    parser = argparse.ArgumentParser(description="AURA AI Python Core")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    serve(args.host, args.port)

if __name__ == "__main__":
    main()
