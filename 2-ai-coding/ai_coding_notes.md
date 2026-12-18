# AI Coding

## Code written by AI
Antigravity wrote components/styling.py, which draws the KPI tiles, the hero header and the glass tables for the Inventory Reorder Advisor. A copy of the fixed helper and a small demo are in kpi_html_fix.py in this folder.

## The bug I found
The KPI tiles did not render as cards. The raw HTML tags (div, span, kpi-card) were printed on screen as a block of code next to the first real tile.

## The fix
Streamlit markdown treats any line indented by four or more spaces as a code block. The AI had written the HTML inside indented triple quoted strings. I added a helper that removes indentation and blank lines, and switched every snippet to a single line string:

def html(snippet: str) -> str:
    dedented = textwrap.dedent(snippet).strip()
    lines = [line.strip() for line in dedented.splitlines() if line.strip()]
    return "\n".join(lines)

## How I found it
The screenshot showed literal tags on the page, so I knew the HTML was not being parsed. Reading the code, I saw the indented strings passed to st.markdown with unsafe_allow_html=True. The markdown indentation rule explained it. After the fix, I reloaded the app and the tiles rendered, and a grep for lines starting with four spaces in the markup helpers came back empty.

## Other bugs from the same build
* The sidebar could not be reopened after closing it. A CSS rule hid the toolbar, and a forced width stayed applied when the sidebar was collapsed. Fix: hide the toolbar with visibility, and set the width only when aria-expanded is true.
* A Streamlit warning appeared because the slider and the model select had both a key and a default value. Fix: set the defaults in session_state and remove value and index from the widgets.
* An IndentationError appeared after I pasted a patch into app.py with one extra space. Fix: replaced the whole function so the indentation was consistent.
