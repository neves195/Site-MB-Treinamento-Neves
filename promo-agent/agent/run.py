"""Uso:
  python -m agent.run --dry-run                 # busca de verdade, só imprime
  python -m agent.run --fixtures tests/fixtures # offline, usa JSONs de exemplo
  python -m agent.run                           # busca e envia no WhatsApp
"""
import argparse
import json
from datetime import date
from pathlib import Path

import yaml

from . import filters, notify, profile as profile_mod
from .history import History
from .scoring import rank
from .sources import mercadolivre, rss


def collect(cfg: dict, fixtures: str | None):
    if fixtures:
        for cat in ("gpu", "ssd"):
            payload = json.loads((Path(fixtures) / f"ml_{cat}.json").read_text())
            yield from mercadolivre.parse(payload, cat)
        return
    src = cfg["sources"]
    if src["mercadolivre"]["enabled"]:
        for cat in ("gpu", "ssd"):
            yield from mercadolivre.fetch(cfg[cat]["queries"], cat, src["mercadolivre"]["limit"])
    if src["rss"]["enabled"] and src["rss"]["feeds"]:
        def cat_of(title):
            if filters.match_gpu(title, cfg["gpu"]):
                return "gpu"
            return "ssd" if filters.match_ssd(title, cfg["ssd"]) else None
        yield from rss.fetch(src["rss"]["feeds"], cat_of)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--profile", default="profile.yaml")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--fixtures")
    args = ap.parse_args(argv)
    rules = yaml.safe_load(Path(args.config).read_text())
    profile = yaml.safe_load(Path(args.profile).read_text())
    cfg = profile_mod.build(rules, profile)
    today = date.today()

    raw = list(collect(cfg, args.fixtures))
    seen, offers = set(), []
    for o in raw:
        o = filters.classify(o, cfg["gpu"], cfg["ssd"])
        if o and o.url not in seen:
            seen.add(o.url)
            offers.append(o)
    offers = filters.drop_suspects(offers, cfg["scoring"]["suspect_below_median"])

    hist = History(":memory:" if args.fixtures else cfg["history"]["db_path"])
    hist.annotate(offers, cfg["history"]["window_days"], today)
    ranked = rank(offers, cfg["scoring"]["top_n"])
    hist.record(offers, today)

    msg = notify.format_message(ranked, today.strftime("%d/%m/%Y"), cfg["gpu"]["max_price"], cfg["ssd"]["max_price"])
    print(msg)
    if not (args.dry_run or args.fixtures):
        notify.send_whatsapp(msg, cfg["whatsapp"]["provider"])
        print("\n[enviado no WhatsApp]")


if __name__ == "__main__":
    main()
