from __future__ import annotations
import argparse
import os
from dotenv import load_dotenv

from adapters.sql_adapter import SqlAdapter
from adapters.back4app_adapter import Back4appAdapter

def main():
    load_dotenv()

    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="mode", required=True)

    p_sql = sub.add_parser("sql")
    p_sql.add_argument("--dsn", required=True)
    p_sql.add_argument("command", choices=["demo"])

    p_b = sub.add_parser("back4app")
    p_b.add_argument("command", choices=["demo"])

    args = p.parse_args()

    if args.mode == "sql":
        adapter = SqlAdapter(dsn=args.dsn)
        if args.command == "demo":
            adapter.demo()
        return

    if args.mode == "back4app":
        adapter = Back4appAdapter(
            server_url=os.getenv("PARSE_SERVER_URL", "https://parseapi.back4app.com"),
            app_id=os.environ["PARSE_APP_ID"],
            rest_key=os.environ["PARSE_REST_KEY"],
            username=os.environ["PARSE_USERNAME"],
            password=os.environ["PARSE_PASSWORD"],
        )
        if args.command == "demo":
            adapter.demo()
        return

if __name__ == "__main__":
    main()
