#!/usr/bin/env python3
"""Snowflake SAP Partner Team attribution on every public demo app.

    python3 tools/watermark.py            # write the block into every public app's index.html (idempotent)
    python3 tools/watermark.py --check    # list apps whose index.html is missing it or out of date (exit 1)
    python3 tools/watermark.py --list     # where each public app's index.html is

The block sits outside the React root (#root), so no app code changes. It has three parts:
  - a corner badge: "Snowflake SAP Partner Team", "Contact to learn more" and the contact email;
  - a faint tiled "Snowflake SAP Partner Team" watermark (pointer-events: none, so the app stays usable);
  - author / copyright meta tags.
It is wrapped in BEGIN/END markers, so a re-run replaces it. Edit TEAM, CONTACT or BLOCK below, then re-run.
"""
import argparse
import urllib.parse
import pathlib
import re
import sys

HOME = pathlib.Path.home()
TEAM = "Snowflake SAP Partner Team"
CONTACT = "dave.freriks@snowflake.com"
YEAR = "2026"
BEGIN, END = "<!-- snowflake-sap-partner-team:begin -->", "<!-- snowflake-sap-partner-team:end -->"

# public site repo -> its index.html (the file Vite builds the site from)
GH, SKILLS = HOME / "Documents/GitHub", HOME / "Documents/SAP/SAP Skills"
APPS = {
    "finance-360-public": SKILLS / "finance-360-public/index.html",
    "sales-360-public": SKILLS / "sales-360-public/index.html",
    "spend-360-public": SKILLS / "spend-360-public/index.html",
    "people-360-public": SKILLS / "people-360-public/index.html",
    "working-capital-360-public": SKILLS / "working-capital-360-public/index.html",
    "supply-chain-360-public": HOME / "Documents/SAP/SAP-Qlikstarts/supply-chain-360-public/index.html",
    "sap-bdc-data-products": SKILLS / "sap-bdc-data-products/client/index.html",
    **{r: GH / r / "index.html" for r in [
        "mfg-order-to-cash-public", "mfg-production-loss-public", "mfg-multi-erp-spend-public", "mfg-procure-to-pay-public",
        "mfg-supply-chain-enterprise-public", "mfg-finance-enterprise-public", "mfg-working-capital-enterprise-public",
        "mfg-sales-enterprise-public", "mfg-spend-enterprise-public", "mfg-people-enterprise-public",
        "mfg-hydrocarbon-accounting-public", "mfg-asset-integrity-public", "mfg-downstream-margin-public",
        "mfg-emissions-mrv-public", "mfg-jv-partner-exchange-public", "mfg-utilities-m2c-public", "sap-jco-extractor-public"]},
    **{r: GH / r / "client/index.html" for r in ["enterprise-ontology", "p2p-ontology", "supply-chain-ontology"]},
}

_tile = ("<svg xmlns='http://www.w3.org/2000/svg' width='420' height='260'><text x='0' y='140' transform='rotate(-24 210 130)' "
         "font-family='Arial,Helvetica,sans-serif' font-size='17' font-weight='600' fill='%2329B5E8' fill-opacity='0.07'>"
         f"{TEAM}</text></svg>")
BLOCK = f"""{BEGIN}
    <!-- (c) {YEAR} Snowflake Inc. Built by the {TEAM}. Contact: {CONTACT} -->
    <meta name="author" content="{TEAM} ({CONTACT})" />
    <meta name="copyright" content="(c) {YEAR} Snowflake Inc. {TEAM}" />
    <style>
      #sf-sap-team-mark {{ position: fixed; inset: 0; z-index: 2147483000; pointer-events: none;
        background-image: url("data:image/svg+xml;utf8,{_tile}"); background-repeat: repeat; }}
      #sf-sap-team-badge {{ position: fixed; right: 14px; bottom: 14px; z-index: 2147483001; display: flex; align-items: center; gap: 10px;
        padding: 8px 12px; border-radius: 10px; background: rgba(17, 86, 127, 0.94); color: #fff; box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
        font: 500 12px/1.3 Arial, Helvetica, sans-serif; letter-spacing: 0; max-width: calc(100vw - 28px); }}
      #sf-sap-team-badge b {{ display: block; font-weight: 700; font-size: 12px; }}
      #sf-sap-team-badge span {{ display: block; opacity: 0.85; font-size: 11px; }}
      #sf-sap-team-badge a {{ color: #fff; background: #29b5e8; padding: 6px 10px; border-radius: 7px; font-weight: 700; font-size: 11.5px;
        text-decoration: none; white-space: nowrap; }}
      #sf-sap-team-badge a:hover {{ background: #56c7ee; }}
      #sf-sap-team-badge svg {{ flex: none; }}
      @media print {{ #sf-sap-team-mark {{ position: absolute; }} }}
    </style>
{END}"""

BADGE = f"""{BEGIN}
    <div id="sf-sap-team-mark" aria-hidden="true"></div>
    <div id="sf-sap-team-badge" role="contentinfo" aria-label="{TEAM}">
      <svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M11 2h2v5.6l3.2-1.9 1 1.7L13 9.9v4.2l4.2 2.5-1 1.7L13 16.4V22h-2v-5.6l-3.2 1.9-1-1.7L11 14.1V9.9L6.8 7.4l1-1.7L11 7.6z"/></svg>
      <div><b>{TEAM}</b><span>&copy; {YEAR} Snowflake Inc. &middot; {CONTACT}</span></div>
      <a href="mailto:{CONTACT}?subject={urllib.parse.quote('SAP + Snowflake demo: learn more')}">Contact to learn more</a>
    </div>
{END}"""

PAT = re.compile(r"\n[ \t]*" + re.escape(BEGIN) + r".*?" + re.escape(END), re.S)


def apply(text: str) -> str:
    """index.html with exactly one head block and one body block; a re-run gives the same file."""
    text = PAT.sub("", text)
    text = re.sub(r"\n([ \t]*)</head>", lambda m: "\n    " + BLOCK + "\n" + m.group(1) + "</head>", text, count=1)
    text = re.sub(r"\n([ \t]*)</body>", lambda m: "\n    " + BADGE + "\n" + m.group(1) + "</body>", text, count=1)
    return text


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    bad = 0
    for repo, f in APPS.items():
        if a.list:
            print(f"{repo:40} {f}")
            continue
        if not f.exists():
            print(f"MISSING  {repo}: {f}")
            bad += 1
            continue
        old = f.read_text()
        if "</head>" not in old or "</body>" not in old:
            print(f"SKIP     {repo}: no </head> or </body>")
            bad += 1
            continue
        new = apply(old)
        if a.check:
            if new != old:
                print(f"OUTDATED {repo}")
                bad += 1
        elif new != old:
            f.write_text(new)
            print(f"wrote    {repo}")
        else:
            print(f"ok       {repo}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
