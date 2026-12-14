#!/usr/bin/env python3
"""Snowflake SAP Partnership Team attribution on every public demo app.

    python3 tools/watermark.py            # write the block into every public app's index.html (idempotent)
    python3 tools/watermark.py --check    # list apps whose index.html is missing it or out of date (exit 1)
    python3 tools/watermark.py --list     # where each public app's index.html is

The block sits outside the React root (#root), so no app code changes. It has three parts:
  - a badge in the top-right corner: the Snowflake logo, "SAP Partnership Team", the contact email and "Contact to learn more";
  - a faint tiled "Snowflake SAP Partnership Team" watermark (pointer-events: none, so the app stays usable);
  - author / copyright meta tags.
It is wrapped in BEGIN/END markers, so a re-run replaces it. Edit TEAM, CONTACT or BLOCK below, then re-run.
"""
import argparse
import urllib.parse
import pathlib
import re
import sys

HOME = pathlib.Path.home()
TEAM = "Snowflake SAP Partnership Team"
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

def snowflake_logo() -> str:
    """The official Snowflake logo (img/snowflake_logo.svg, mark and wordmark) inline, coordinates at one decimal (~30 KB,
    indistinguishable at badge size), so every app has it whether or not it ships the file."""
    src = (pathlib.Path(__file__).resolve().parents[1] / "img" / "snowflake_logo.svg").read_text()
    paths = re.findall(r'<path d="([^"]+)"', src)
    rnd = lambda d: re.sub(r"-?\d+\.\d+", lambda m: ("%.1f" % float(m.group())).rstrip("0").rstrip("."), d)
    return ('<svg class="sf-logo" viewBox="0 0 184 44" role="img" aria-label="Snowflake"><g fill="#29B5E8" transform="translate(0 0.53)">'
            + "".join(f'<path d="{rnd(d)}"/>' for d in paths) + "</g></svg>")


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
      #sf-sap-team-badge {{ position: fixed; top: 10px; right: 12px; z-index: 2147483001; display: flex; align-items: center; gap: 10px;
        padding: 6px 6px 6px 10px; border-radius: 10px; background: rgba(255, 255, 255, 0.96); color: #11567f;
        border: 1px solid rgba(17, 86, 127, 0.18); box-shadow: 0 4px 16px rgba(11, 57, 84, 0.18);
        font: 500 11px/1.25 Arial, Helvetica, sans-serif; letter-spacing: 0; max-width: calc(100vw - 24px); }}
      #sf-sap-team-badge .sf-logo {{ height: 18px; width: auto; flex: none; display: block; }}
      #sf-sap-team-badge .sf-who {{ border-left: 1px solid rgba(17, 86, 127, 0.2); padding-left: 10px; white-space: nowrap; }}
      #sf-sap-team-badge b {{ display: block; font-weight: 700; font-size: 11.5px; color: #11567f; }}
      #sf-sap-team-badge span {{ display: block; color: #5b6b7a; font-size: 10.5px; }}
      #sf-sap-team-badge a {{ color: #fff; background: #29b5e8; padding: 6px 10px; border-radius: 7px; font-weight: 700; font-size: 11px;
        text-decoration: none; white-space: nowrap; }}
      #sf-sap-team-badge a:hover {{ background: #11567f; }}
      @media (max-width: 720px) {{ #sf-sap-team-badge .sf-who {{ display: none; }} }}
      @media print {{ #sf-sap-team-mark {{ position: absolute; }} }}
    </style>
{END}"""

BADGE = f"""{BEGIN}
    <div id="sf-sap-team-mark" aria-hidden="true"></div>
    <div id="sf-sap-team-badge" role="contentinfo" aria-label="{TEAM}">
      {snowflake_logo()}
      <div class="sf-who"><b>SAP Partnership Team</b><span>&copy; {YEAR} Snowflake Inc. &middot; {CONTACT}</span></div>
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
