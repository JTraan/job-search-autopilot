# One search, start to finish

Use this for the first search and for every scheduled one. In a scheduled run nobody is there to answer, so don't ask questions. Make the safe choice and write it in the report.

1. **Is a search due?** Run `python tools/jobs.py due`. If it says `NOT DUE`, stop there and say when the next one is. (Skip this step if they asked for a search in person.)
2. **Read** `profile.md`, `master_resume.md`, and the last batch report. Look at the Decision column too: `python tools/jobs.py decisions`. If they keep skipping something, add a rule under "What I've learned" and follow it.
3. **Search.** Look for postings since the last run, or the last 7 days the first time.
   - Start with the companies' own career pages and the job boards behind them (Greenhouse, Lever, Ashby, Workday, SmartRecruiters). Those are the original postings.
   - If web search mostly shows copies on job sites, read the public job feeds that companies publish through Greenhouse, Lever and Ashby. They list every open job at a company, with the pay and date when the company shares them.
   - Use general web search for the titles and places in `profile.md`. If a big job site shows up in the results, use it to learn that the job exists, then find the same job on the company's page.
   - Do not log in to a site, get around a block, or crawl a site that doesn't allow it.
4. **Open every posting you plan to list.** Check that it is still open, and read the pay, place, must-haves and posting date from the page. If the date isn't visible, look for `datePosted` in the page's own data. If the page doesn't have something, write "not listed". Never fill it in from memory.
5. **Drop** deal breakers, companies on the skip list, pay clearly under the floor, and anything that looks like a scam: asks for money, wants to interview only over a chat app, uses a personal email address, or offers pay far above normal.
6. **Drop repeats.** Write what is left to `found.json` and run `python tools/jobs.py check found.json`. Keep only the ones marked `new`.
7. **Pick the best**, up to the batch size in `settings.json`. Fewer is fine. Never pad the list. But before you settle for less than half a batch, search again with two or three close titles and more of the job boards in step 3. Still short? Say so plainly, and name what would open it up most, with a number for each if you can: a lower pay floor, one more title, or hybrid. In person, ask which one they want. In a scheduled run, put it in the report and change nothing.
8. **Build a custom resume** for each High and Medium fit, following `resume-rules.md`.
9. **Save.** Run `python tools/jobs.py add found.json`, which fills the tracker and clears `found.json`. If the tracker is open in Excel, the script holds the new rows and adds them next time. Say so in the report.
10. **Check for replies**, only if an email connector is connected and they said yes to it. Look for answers from companies in the tracker. List them at the top of the report. Never reply for them.
11. **Write the report** to `batches/YYYY-MM-DD.md` and post the same thing in the chat, then run `python tools/jobs.py ran`.

## found.json

A list of jobs. Leave a value out if the posting doesn't show it.

```json
[{"company": "", "role": "", "fit": "High", "pay": "", "location": "", "posted": "2027-01-04",
  "link": "https://...", "why": "one line", "gap": "one line, or none", "resume": "resumes/..."}]
```

## The report

- Replies waiting for them, if any
- A table: number, company, role, pay, place, fit
- For each job: the link, why it fits, the honest gap, and the two or three lines of the resume that changed
- One last line: "Type apply, maybe or skip in the Decision column, or just tell me the numbers."
