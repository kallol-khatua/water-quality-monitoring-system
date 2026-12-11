import argparse
from .core import invite, migrate

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["migrate", "invite"])
    parser.add_argument("email", nargs="?")
    args = parser.parse_args()
    migrate()
    if args.command == "invite":
        if not args.email or "@" not in args.email:
            parser.error("Supply the recipient email")
        print("One-time invitation (expires in 24 hours):", invite(args.email))

