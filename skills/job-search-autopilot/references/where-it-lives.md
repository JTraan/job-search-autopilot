# Where the job search lives

Scheduled runs start fresh each time, so everything has to be in files. Pick the first option that works.

**1. A folder on their computer (best).** In the Claude desktop app, have them make a folder called `Job Search` and connect it to this conversation, or make a project that uses that folder. Scheduled searches then read and write the same files. The catch: a scheduled task that uses a folder only runs while the computer is awake and the Claude app is open. Say this before they choose a time.

**2. Google Drive.** If a Drive connector that can create files is connected, keep the text files and the tracker there, and use a Google Sheet with the same columns as the tracker. The schedule can then run with the computer off. The scripts can't open a Google Sheet, so do the date check and the repeat check yourself, by reading the sheet, using the same rules.

**3. No schedule.** On the free plan, or with neither of the above, build the files and give them back as downloads. They keep the folder and upload it whenever they want a search. Everything works except the automatic part. Scheduled tasks need a paid Claude plan.

If you are not sure what the current app offers, check Claude's own help pages instead of guessing.

## The folder

```
Job Search/
  profile.md          what they want
  answers.md          the basics that forms ask for
  master_resume.md    every true fact, the source for all resumes
  settings.json       the schedule and the last run date
  Job Tracker.xlsx    every job found, with a Decision column
  batches/            one short report per search
  resumes/            one tailored resume per job
  tools/              jobs.py and resume.py from this skill
```

`answers.md` and the resumes hold personal details. Tell them not to share the folder.
