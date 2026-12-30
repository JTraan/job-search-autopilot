# Job Search Autopilot: a Claude job search skill

Upload your resume, answer a few questions, and Claude sets up your whole job search. It looks for new jobs on your schedule and builds a **custom resume for every role**, so a recruiter can see the match in the first few seconds. You pick the jobs, and you press submit.

## Get it

1. Download [job-search-autopilot.zip](../../raw/main/job-search-autopilot.zip). Don't unzip it.
2. In Claude, turn on code execution and file creation under **Settings > Capabilities**.
3. Open **Plugins**, choose **Add**, and upload the zip. If your sidebar shows **Customize** instead, go to **Skills**, then **Upload a skill**.
4. Make a folder called `Job Search` on your computer and connect it to your chat in the Claude desktop app.
5. Start a new chat and say: *Set up my job search for me. Here's my resume. Ask me whatever you need to know.*

Claude's own guide to skills: https://support.claude.com/en/articles/12512180-using-skills-in-claude

The skill works on the free plan. Automatic searches use Claude's scheduled tasks, which need a paid plan. If your files are in a folder on your computer, it has to be awake with the Claude app open when a search runs.

## What it does

- **Custom resumes.** One master resume with every true fact, then a new version for each job with the best match in the top third. A fact check flags any number, tool or job title that isn't in your master resume.
- **Recruiter notes.** A short message about your best match for the role, for you to send.
- **Form answers.** Name, links, work authorization, notice period, pay and more, saved once and reused.
- **Automatic searches.** Every day, weekdays, every other day, Mondays and Thursdays, once a week, or almost any rhythm you can describe.
- **A tracker.** Every job with its fit, pay, link and an apply, maybe or skip column. It leaves out jobs you've already seen and counts your callbacks.
- **Help applying.** It fills in the basics and stops before the submit button.

## What it won't do

- Submit an application, send a message or create an account for you
- Add a skill, number or job you don't have
- Ask for your password, Social Security number, date of birth or bank details

## Please read

Nobody can promise you an interview, and this doesn't. Check every resume and form before you send it. Some job sites, LinkedIn among them, don't allow bots or automated tools on their pages, so use the company's own application page. Your folder holds personal details, so don't share it. Not affiliated with Anthropic, LinkedIn or any job site.
