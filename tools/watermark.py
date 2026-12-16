#!/usr/bin/env python3
"""Snowflake Tiger Tech Team attribution on every demo app: the public GitHub Pages sites and the internal / local apps.

    python3 tools/watermark.py            # write the block into every app's index.html (idempotent)
    python3 tools/watermark.py --check    # list apps whose index.html is missing it or out of date (exit 1)
    python3 tools/watermark.py --list     # where each app's index.html is
    python3 tools/watermark.py --public   # only the 27 public GitHub Pages apps

The block sits outside the React root (#root), so no app code changes. It has three parts:
  - a badge in the top-right corner: the Snowflake logo, "Tiger Tech Team" and "Created by {CREATOR}";
  - a faint tiled "Snowflake Tiger Tech Team" watermark (pointer-events: none, so the app stays usable);
  - author / copyright meta tags.
It is wrapped in BEGIN/END markers, so a re-run replaces it. Edit TEAM, CREATOR or BLOCK below, then re-run.
"""
import argparse
import pathlib
import re
import sys

HOME = pathlib.Path.home()
TEAM = "Snowflake Tiger Tech Team"
CREATOR = "Dave Freriks - Field CTO for SAP"
YEAR = "2026"
BEGIN, END = "<!-- snowflake-sap-partner-team:begin -->", "<!-- snowflake-sap-partner-team:end -->"

# public site repo -> its index.html (the file Vite builds the site from)
GH, SKILLS = HOME / "Documents/GitHub", HOME / "Documents/SAP/SAP Skills"
APPS = {
    "sap-bdc-finance-public": SKILLS / "finance-360-public/index.html",
    "sap-bdc-sales-public": SKILLS / "sales-360-public/index.html",
    "sap-bdc-spend-public": SKILLS / "spend-360-public/index.html",
    "sap-bdc-people-public": SKILLS / "people-360-public/index.html",
    "sap-bdc-working-capital-public": SKILLS / "working-capital-360-public/index.html",
    "sap-bdc-supply-chain-public": HOME / "Documents/SAP/SAP-Qlikstarts/supply-chain-360-public/index.html",
    "sap-bdc-data-products": SKILLS / "sap-bdc-data-products/client/index.html",
    **{r: GH / r / "index.html" for r in [
        "mfg-order-to-cash-public", "mfg-production-loss-public", "mfg-energy-carbon-public", "mfg-multi-erp-spend-public", "mfg-procure-to-pay-public",
        "mfg-supply-chain-enterprise-public", "mfg-finance-enterprise-public", "mfg-working-capital-enterprise-public",
        "mfg-sales-enterprise-public", "mfg-spend-enterprise-public", "mfg-people-enterprise-public",
        "mfg-hydrocarbon-accounting-public", "mfg-asset-integrity-public", "mfg-downstream-margin-public",
        "mfg-emissions-mrv-public", "mfg-jv-partner-exchange-public", "mfg-utilities-m2c-public", "sap-jco-extractor-public"]},
    **{r: GH / r / "client/index.html" for r in ["enterprise-ontology", "p2p-ontology", "supply-chain-ontology"]},
}

# Internal and local apps (not public): the use-case apps and Warp Core tools, the SAP BDC Native App clients and the
# local working copies the public sites are built from. Customer packages drop the block (package_use_case.py SCRUB_RULES).
# Customer one-offs (WBD, BW extract / Viega, Mosaic netback, expense-desk) are deliberately not branded.
MFG = GH / "mfg-use-cases"
INTERNAL = {
    **{f"mfg-use-cases/{u}": MFG / "use_cases" / u / "app/client/index.html" for u in [
        "01_multi_erp_spend", "03_production_loss", "23_energy_carbon", "09_order_to_cash", "10_procure_to_pay", "11_supply_chain_enterprise",
        "12_finance_enterprise", "13_working_capital_enterprise", "14_sales_enterprise", "15_spend_enterprise",
        "16_people_enterprise", "30_hydrocarbon_accounting", "31_asset_integrity", "32_downstream_margin", "33_emissions_mrv",
        "34_jv_partner_exchange", "35_utilities_meter_to_cash"]},
    "mfg-use-cases/warp_core_studio": MFG / "apps/warp_core_studio/client/index.html",
    "mfg-use-cases/warp_core_lite": MFG / "apps/warp_core_lite/client/index.html",
    **{f"sap-bdc-{d}-360 (native app)": SKILLS / f"sap-bdc-{d}-360/service/app/client/index.html"
       for d in ["finance", "sales", "spend", "people", "supply-chain", "working-capital"]},
    "sap-jco-snowflake (local app)": SKILLS / "sap-jco-snowflake/sap_jco_extractor_react/client/index.html",
    "SAP-Qlikstarts/supply_chain_360_native_app": HOME / "Documents/SAP/SAP-Qlikstarts/supply_chain_360_native_app/service/app/client/index.html",
    "SAP-Qlikstarts/supply_chain_dashboard_react": HOME / "Documents/SAP/SAP-Qlikstarts/supply_chain_dashboard_react/client/index.html",
    **{f"local/{a}": SKILLS / a / "client/index.html" for a in [
        "enterprise_ontology_react", "finance_dashboard_react", "ontology_explorer_react", "people_360_react", "sales_360_react",
        "sap_bdc_ontology_react", "spend_360_react", "working_capital_360_react"]},
    "local/finance_360_native_app": SKILLS / "finance_360_native_app/service/app/client/index.html",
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
    <!-- (c) {YEAR} Snowflake Inc. Built by the {TEAM}. Created by {CREATOR}. -->
    <meta name="author" content="{CREATOR}, {TEAM}" />
    <meta name="copyright" content="(c) {YEAR} Snowflake Inc. {TEAM}" />
    <style>
      #sf-sap-team-mark {{ position: fixed; inset: 0; z-index: 2147483000; pointer-events: none;
        background-image: url("data:image/svg+xml;utf8,{_tile}"); background-repeat: repeat; }}
      #sf-sap-team-badge {{ position: fixed; top: 10px; right: 12px; z-index: 2147483001; display: flex; align-items: center; gap: 10px;
        padding: 7px 12px 7px 10px; border-radius: 10px; background: rgba(255, 255, 255, 0.96); color: #11567f;
        border: 1px solid rgba(17, 86, 127, 0.18); box-shadow: 0 4px 16px rgba(11, 57, 84, 0.18);
        font: 500 11px/1.25 Arial, Helvetica, sans-serif; letter-spacing: 0; max-width: calc(100vw - 24px); }}
      #sf-sap-team-badge .sf-logo {{ height: 18px; width: auto; flex: none; display: block; }}
      #sf-sap-team-badge .sf-who {{ border-left: 1px solid rgba(17, 86, 127, 0.2); padding-left: 10px; white-space: nowrap; }}
      #sf-sap-team-badge b {{ display: block; font-weight: 700; font-size: 11.5px; color: #11567f; }}
      #sf-sap-team-badge span {{ display: block; color: #5b6b7a; font-size: 10.5px; }}
      @media (max-width: 560px) {{ #sf-sap-team-badge .sf-who span {{ display: none; }} }}
      @media print {{ #sf-sap-team-mark {{ position: absolute; }} }}
    </style>
{END}"""

BADGE = f"""{BEGIN}
    <div id="sf-sap-team-mark" aria-hidden="true"></div>
    <div id="sf-sap-team-badge" role="contentinfo" aria-label="{TEAM}">
      {snowflake_logo()}
      <div class="sf-who"><b>Tiger Tech Team</b><span>Created by {CREATOR}</span></div>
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
    ap.add_argument("--public", action="store_true", help="only the public GitHub Pages apps")
    a = ap.parse_args(argv)
    bad = 0
    for repo, f in (APPS if a.public else {**APPS, **INTERNAL}).items():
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
