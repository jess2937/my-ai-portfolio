# AI Slide Outline

Topic: Inventory Reorder Advisor (AI-13)

**Slide 1: Problem**
* Store managers miss reorders and run out of stock
* Writing a purchase email for every supplier is slow

**Slide 2: Solution workflow**
* Upload the CSV and validate the columns
* pandas calculates days of stock left, reorder quantity and cost
* Flag items where days left is less than the lead time
* Group by supplier, the AI writes the wording, Python inserts the numbers

**Slide 3: Live demo**
* Load the sample CSV of 75 products
* Dashboard shows 30 flagged items across 6 suppliers
* Generate the emails and download the reorder list

**Slide 4: Testing and improvement**
* Test cases include zero sales, negative stock, missing columns and an empty file
* One prompt change (version 1 to version 2), retested, results reported honestly

**Slide 5: Responsible AI**
* Emails are drafts that a human reviews
* Each supplier only sees its own items
* Numbers in every email are checked against pandas
* No real personal data is used

**Slide 6: Learnings**
* Keep calculations out of the language model
* Test the interface early and read screenshots carefully

## What I verified
* The figures on slides 3 come from the app, and the test list matches test-log.md.
* The responsible AI points match checks that exist in the code.
