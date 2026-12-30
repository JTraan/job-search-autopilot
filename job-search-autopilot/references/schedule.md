# Setting the schedule

Scheduled tasks need a paid Claude plan. Use the scheduled task tool if you have one. If not, walk them through **Scheduled > New task** in the Claude app and give them the prompt below to paste.

Claude's own choices include daily, weekdays and weekly. For any other rhythm, schedule the task **daily** at their time. `python tools/jobs.py due` then checks the last run date, and the task stops right away on the days in between.

| They say | Schedule the task | Run once |
|---|---|---|
| Every day | Daily | `python tools/jobs.py every "daily"` |
| Weekdays | Weekdays | `python tools/jobs.py every "weekdays"` |
| Every other day | Daily | `python tools/jobs.py every "every 2 days"` |
| Every 3 days | Daily | `python tools/jobs.py every "every 3 days"` |
| Mondays and Thursdays | Daily | `python tools/jobs.py every "mon, thu"` |
| Once a week | Weekly, on that day | `python tools/jobs.py every "sun"` |
| Every other week | Daily | `python tools/jobs.py every "every 2 weeks mon"` |
| The 1st and 15th | Daily | `python tools/jobs.py every "day 1, 15"` |
| Morning and evening | Two daily tasks | `python tools/jobs.py every "twice a day"` |
| Pause | Turn the task off | `python tools/jobs.py every "paused"` |

If the computer was off on a search day, the next daily check notices and catches up. A weekly task waits for its next day, so choose daily if they want catching up.

## The prompt for the scheduled task

Pick their Job Search folder for the task.

> Use the job-search-autopilot skill on my Job Search folder and do one scheduled search. First run `python tools/jobs.py due`. If it says NOT DUE, stop and tell me the next date. If it's due, follow the skill's search run: find new postings that match profile.md, drop repeats, tailor a resume from master_resume.md for the good fits, update the tracker and write the batch report. Use only facts from my files. Do not apply, sign in, message anyone or create an account.

## Before you call it done

1. Run the task once by hand and check that a new report landed in `batches`.
2. Tell them what the task needs: with a folder, the computer awake and the Claude app open at that time.
3. Tell them the next search date from `python tools/jobs.py due`.
