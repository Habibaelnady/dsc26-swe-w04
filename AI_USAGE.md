# AI usage

Keep all three headings exactly as they are. If this file is missing or any heading is
missing, the grader stops and gives 0 ("AI_USAGE.md missing or incomplete"). The content
is not scored, but your Track Mentor reads it and the W8 defence can ask about it.

## Tools

I used ChatGPT to plan the API, and contract tests, and review the test cases. I used VS Code to write the tests and pytest to run them and check the results.

## What AI got wrong
The initial test suggestions needed to be checked against the actual project files and SPEC.md. I reviewed the expected behavior and fixture values to make sure the tests matched the provided implementation instead of relying on assumptions.

## In my own words

My first draft did not properly test the inbox priority order It only checked that transfers appeared in the response I added a test that creates a high-priority transfr before an urgent one and checks that the urgent transfer appears first

it does not tell us which error happens onthe other hand checking the problem type makes sure the API returned the exact expected error such as /problems/not-pending instead of another error with the same status code 

1. Pick one mutant your first draft of tests did not kill. Why not, and what did you add?

2. Why is a test that only asserts `status_code == 409` weaker than one that asserts the problem `type`?
