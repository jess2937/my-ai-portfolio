"""Live prompt experiment: improvement_v1 vs improvement_v2 on the sample CSV."""
import re
import sys
import time
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from config.settings import SAMPLE_CSV_PATH, get_groq_api_key, get_groq_model
from core.inventory import analyze_inventory_source
from services.groq_service import GroqInventoryAdvisor

RUNS = 2
VERSIONS = ["improvement_v1.txt", "improvement_v2.txt"]
LOG = ROOT / "test-log.md"


def main() -> None:
    if not get_groq_api_key():
        print("No GROQ_API_KEY found. Add it to .env and run again.")
        return

    analysis = analyze_inventory_source(Path(SAMPLE_CSV_PATH).read_bytes(), safety_stock_days=7)
    groups = analysis.supplier_groups
    sku_map = {s: {i["sku"] for i in g["items"]} for s, g in groups.items()}
    model = get_groq_model()
    advisor = GroqInventoryAdvisor(model_name=model)

    stats, failures = {}, []
    for version in VERSIONS:
        total = ai_ok = num_ok = iso_ok = 0
        for run in range(1, RUNS + 1):
            for sup, grp in groups.items():
                others = {sku for o, ss in sku_map.items() if o != sup for sku in ss}
                d = advisor.generate_supplier_email(
                    supplier_group=grp,
                    other_supplier_skus=others,
                    prompt_template_name=version,
                )
                total += 1
                used_ai = d.source == "groq_api"
                ai_ok += used_ai
                num_ok += bool(d.verified_against_pandas)
                iso_ok += not any(s in d.body for s in others)
                if not used_ai:
                    reason = (d.error_message or "no reason given")[:140]
                    failures.append(f"{version}, run {run}, {sup}: {reason}")
                print(f"{version} run {run} {sup}: ai={used_ai}")
                time.sleep(2)
        stats[version] = (total, ai_ok, num_ok, iso_ok)

    t1, a1, _, _ = stats[VERSIONS[0]]
    t2, a2, _, _ = stats[VERSIONS[1]]
    if a2 > a1:
        verdict = f"The change helped: AI output was accepted {a2} of {t2} times with version 2, against {a1} of {t1} with version 1."
    elif a2 == a1:
        verdict = f"The change made no difference: AI output was accepted {a2} of {t2} times for both versions."
    else:
        verdict = f"The change made things worse: AI output was accepted {a2} of {t2} times with version 2, against {a1} of {t1} with version 1."

    rows = "\n".join(
        f"| {v} | {s[0]} | {s[1]} of {s[0]} | {s[2]} of {s[0]} | {s[3]} of {s[0]} | {s[0] - s[1]} |"
        for v, s in stats.items()
    )
    fail_text = "\n".join(f"* {f}" for f in failures) if failures else "* No fallbacks were needed in this run."

    section = f"""
---

## Improvement and Re-test (live Groq, {date.today().isoformat()})

**Model:** {model}
**Method:** each version drafted one email per supplier ({len(groups)} suppliers), {RUNS} runs each, using the same sample data and a 7 day safety buffer.
**Prompt change under test:** improvement_v1.txt (baseline) compared with improvement_v2.txt (revised). [Add one line describing the wording you changed.]

| Prompt version | Emails drafted | AI output accepted | Numbers match pandas | Supplier isolation clean | Fallback used |
|---|---|---|---|---|---|
{rows}

**Verdict:** {verdict}

Numbers in every final email match pandas by design, because Python inserts them and the code checks them. The measure that can change between prompts is how often the AI wording passes validation without the template fallback.

## Failure Observations
{fail_text}
"""

    text = LOG.read_text(encoding="utf-8") if LOG.exists() else "# Test Log\n"
    idx = text.find("## Live Groq Integration Verification Checklist")
    if idx != -1:
        text = text[:idx].rstrip().rstrip("-").rstrip() + "\n"
    if a1 + a2 > 0:
        text = re.sub(
            r"- \*\*Live Groq API Status:\*\*.*",
            f"- **Live Groq API Status:** **VERIFIED** on {date.today().isoformat()} with {model}. See the improvement section below.",
            text,
            count=1,
        )
    LOG.write_text(text + section, encoding="utf-8")
    print("\nDone. test-log.md updated.")
    print(verdict)


if __name__ == "__main__":
    main()
