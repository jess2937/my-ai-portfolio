# AI Summary

Task given to the AI: summarise the AI-13 assignment brief so I could plan my build.

**Summary:**
The assignment is to build an Inventory Reorder Advisor with Streamlit, pandas and the Groq API. The app loads an inventory CSV of at least 70 rows, checks that the seven required columns are present, and uses pandas to work out days of stock left and the reorder quantity. Items whose days of stock left is less than the supplier lead time are flagged. Flagged items are grouped by supplier, and the AI drafts one purchase request email per supplier plus a priority summary. The key rule is that the AI writes only the wording while Python inserts every quantity and cost. The submission needs a GitHub repo, a live Streamlit link, prompts, a test log with at least 10 tests, one prompt improvement with a retest, and a README.

## What I verified
* The column names and the 70 row minimum match the assignment PDF.
* The flag rule uses "less than" the lead time, so an item exactly at the lead time is not flagged.
* The AI rule (numbers from Python, wording from the AI) is stated in the brief and my app follows it.
* The submission list was compared with the PDF checklist item by item.
