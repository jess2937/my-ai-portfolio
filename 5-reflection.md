# Reflection

## What AI did well
Antigravity built the full structure quickly: the pandas reorder logic, the Groq client with fallbacks, the test suite and a first working Streamlit app. It was also good at CSS once I gave it exact values, and at writing the tests for edge cases like zero sales and negative stock.

## Where it failed
The first interface looked flat and unprofessional. KPI cards showed raw HTML, several buttons did nothing, the content was once hidden behind the background and the sidebar could not be reopened. A paste of mine also caused an indentation error. The AI repeated some mistakes until I described the cause precisely. I also ran out of tokens near the deadline, so I had to move to small targeted patches.

## What I learned
Exact constraints beat vague words. "Use glassmorphism" produced a weak result, while stated blur, colours and one HTML rule produced a good one. The AI should write wording only, and Python should supply every number. Screenshots are the fastest way to show a UI bug, and tests are the fastest way to prove a fix.

## What I will do differently
I will build in small phases and commit after each one. I will check the interface in the browser early, not at the end. I will keep prompts short and specific so they use fewer tokens, ask for patches instead of full rewrites, and leave more time before a deadline.
