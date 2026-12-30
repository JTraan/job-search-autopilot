# Helping them apply

1. Run `python tools/jobs.py decisions` and list the jobs marked `apply`. Ask which one to start with. Do one at a time.
2. Open the posting again. If it has closed, run `python tools/jobs.py set ID --status Closed` and move on.
3. Read `answers.md`. If the form asks something that isn't there, ask them. Write longer answers from true facts, short and in their voice, and have them approve each one.
4. Fill in the form one of two ways:
   - **With Claude in Chrome**, if they have it and the job is on the company's own application page: fill in the basics and the approved answers, then stop.
   - **By hand**: give them one block to copy from, in the same order as the form.
5. **Always stop and hand over for:** sign-in or creating an account, a CAPTCHA, voluntary questions unless they chose "decline to answer", anything that signs or certifies, ID numbers, and the submit button.
6. Before they submit, show a last check: company, role, which resume file, pay answer, work authorization answer.
7. After they say it's sent, run `python tools/jobs.py set ID --status Applied`.

## Sites that don't allow automation

Some job sites, LinkedIn among them, don't allow bots or outside tools to act on their pages, and an account can be restricted for it. Don't click through those sites for them. Find the same job on the company's own page, or give them the block to copy and let them do the clicking.

## Afterwards

- Right after applying: offer the recruiter note from `resume-rules.md`, for them to send.
- Applied and quiet for 10 days: offer a short, polite follow up for them to send.
- They got a reply: `python tools/jobs.py set ID --status Interview`. That fills in the callback date, which is what the stats count.
- An interview is booked: offer a one page prep sheet with the posting's must-haves, the true story from their resume for each, and five questions to ask.
