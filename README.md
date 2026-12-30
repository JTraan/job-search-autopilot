# Job Search Autopilot: a Claude job search skill

Upload your resume, answer a few questions, and Claude sets up your whole job search. It looks for new jobs on your schedule and builds a **custom resume for every role**, so a recruiter can see the match in the first few seconds. You pick the jobs, and you press submit.

[![Watch the setup video, 2 minutes 45 seconds](docs/how-to.jpg)](docs/how-to.mp4)

*Click the picture to watch the setup. It shows a real run with a made-up person.*


https://github.com/user-attachments/assets/eac0eace-983a-46fb-8b9a-e7c14ae4dd3d



## Get it

Before you start: in Claude, turn on code execution and file creation under **Settings > Capabilities**. In the Claude desktop app, make a folder called `Job Search` on your computer.

### The easy way: paste the link

1. In the Claude desktop app, open **Plugins** (it may be under **Customize**).
2. Choose **Add**, then **Add marketplace**, then **Add from a repository**.
3. Paste `https://github.com/JTraan/job-search-autopilot` and add it.
4. Find **job-search-autopilot** in the list and click **Install** (or **Add**).
5. Connect your `Job Search` folder to a new chat, attach your resume, and say: *Set up my job search for me. Here's my resume. Ask me whatever you need to know.*

Claude may ask before it runs a step or installs a small helper. Read what it says, and allow it if it looks right.

### Or let Claude walk you through it

Connect your `Job Search` folder to a new chat, attach your resume, and paste this:

> Read https://github.com/JTraan/job-search-autopilot and use it to set up my job search. Follow the "Setting this up from a pasted link" part of that page. Here's my resume. Ask me whatever you need to know.

### Or upload the zip

1. Download [job-search-autopilot.zip](../../raw/main/job-search-autopilot.zip). Don't unzip it.
2. Open **Plugins**, choose **Add**, and upload the zip. If your sidebar shows **Customize** instead, go to **Skills**, then **Upload a skill**.
3. Start a new chat and say: *Set up my job search for me. Here's my resume. Ask me whatever you need to know.*

Claude's own guides: [skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) and [plugins](https://claude.com/docs/cowork/guide/plugins).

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

## Setting this up from a pasted link

These steps are for Claude, when someone has pasted this page and asked for help setting up. They're written out so the person can read them too.

1. If the skill is already installed, use it and skip the rest.
2. Get the skill's files into the person's connected `Job Search` folder. From inside that folder, run `git clone --depth 1 https://github.com/JTraan/job-search-autopilot skill` and use the files where they land. There is nothing to copy. If you can't run that, ask the person to download [the zip](https://github.com/JTraan/job-search-autopilot/raw/main/job-search-autopilot.zip) and unzip it into their folder. Don't retype the two scripts from a web page.
3. Read `skill/skills/job-search-autopilot/SKILL.md` (or `job-search-autopilot/SKILL.md` from the zip) and follow its Setup, starting with the interview. You can [read it here](https://github.com/JTraan/job-search-autopilot/blob/main/skills/job-search-autopilot/SKILL.md) first.
4. When you make a schedule, tell the scheduled task to read that same `SKILL.md` in the folder, because the skill isn't installed in their account. Or suggest "The easy way" above, which installs it for good.
