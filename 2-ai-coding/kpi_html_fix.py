"""Demo of the KPI HTML bug and its fix (no Streamlit needed)."""
import textwrap


def html(snippet: str) -> str:
    """Remove indentation and blank lines so markdown never treats HTML as code."""
    dedented = textwrap.dedent(snippet).strip()
    lines = [line.strip() for line in dedented.splitlines() if line.strip()]
    return "\n".join(lines)


# BEFORE (AI version): lines indented by 4 or more spaces become a code block in markdown
broken = """
    <div class="kpi-card">
        <span class="kpi-label">Reorder Required</span>
        <div class="kpi-value">30</div>
    </div>
"""

# AFTER: the helper returns clean lines with no leading spaces
fixed = html(broken)

if __name__ == "__main__":
    print("Lines still indented in broken version:", sum(l.startswith("    ") for l in broken.splitlines()))
    print("Lines still indented in fixed version:", sum(l.startswith(" ") for l in fixed.splitlines()))
