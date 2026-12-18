# Five Best Prompts

## Prompt 1: Supplier purchase email (wording only)
**Original weak prompt:**
Write a purchase request email to the supplier for the items that need reordering, with the quantities and costs.

**Improved prompt:**
Role: procurement assistant. Input is only the supplier name, the product names with their urgency, and the manager name. Return JSON only with the keys supplier, subject and body. The body must contain exactly one {{ITEMS_TABLE}} token, one {{TOTAL_COST}} token and sign off with {{MANAGER_NAME}}. Never write digits, quantities, prices or totals. Keep the body under 150 words. (Files: prompts/improvement_v1.txt and prompts/improvement_v2.txt)

**Measured result:**
The weak prompt lets the model invent quantities and prices, which breaks the critical rule of the assignment. With the improved prompt, Python inserts every number from pandas, so the model only writes wording. Version comparison on the same suppliers: valid JSON [x of y], placeholders correct [x of y], digit leaks [x of y] (copy these from 4-ai-mini-project/test-log.md).

## Prompt 2: Priority summary
**Original weak prompt:**
Write a summary of which inventory items are most urgent.

**Improved prompt:**
Input is the top 10 most urgent items with sku, product_name, supplier, days_left, lead_time_days and urgency, all precomputed by pandas. Write a short plain text summary using only the numbers provided. Do not calculate or estimate anything.

**Measured result:**
The code checks every number in the summary against the input rows. If a number is not in the input, it retries once and then uses a template summary written in Python. Summaries that passed the check on the first try: [x of y] (from test-log.md).

## Prompt 3: Glassmorphism UI
**Original weak prompt:**
Use glassmorphism for the UI.

**Improved prompt:**
A design brief in the style of Apple iOS: a soft gradient wallpaper, glass cards with a stated blur, translucent white background, 1px light border and 24px radius, pill buttons with gradients, segmented control tabs, SVG icons in the KPI tiles, readable contrast on every text element. Plus one hard rule: every custom HTML snippet must be a single line string with no leading spaces.

**Measured result:**
Weak prompt output: a flat dark navy page, the KPI card HTML printed as raw code on screen, and several dead buttons. Improved output: KPI tiles rendered correctly with icons, five working tabs, a sidebar, readable charts and tables. I judged this by comparing screenshots before and after.

## Prompt 4: Fixing dead buttons
**Original weak prompt:**
Most of the buttons are not working. Fix them.

**Improved prompt:**
Audit every st.button, st.download_button, selectbox, slider, checkbox and uploader. Give each a unique key and a real effect through session_state or an on_click callback. Remove any control that does nothing. Add AppTest checks that Load sample CSV fills the data, Reset clears it and template emails are created without an API key.

**Measured result:**
After the audit every control had a key and an effect: Load sample CSV, Reset app, the safety buffer slider, Generate emails, Use template emails, Regenerate, and the three download buttons. Checked by clicking each one and with the AppTest suite in tests/ ([x] tests passed, from test-log.md).

## Prompt 5: Blank page and lost sidebar
**Original weak prompt:**
I just see colourful blobs, what is this? (with a screenshot)

**Improved prompt:**
Content is hidden under the background layer. Put the wallpaper on stApp, put the orbs on ::before and ::after with z-index 0 and pointer-events none, give all content layers position relative and z-index 1, make the container backgrounds transparent, never hide stHeader, and apply the sidebar width only when aria-expanded is true.

**Measured result:**
The page content came back, and the sidebar could be closed and reopened. The cause was two CSS rules: the background layer sat above the content, and a forced sidebar width stayed in place after the sidebar was collapsed.
