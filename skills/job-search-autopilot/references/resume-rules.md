# A custom resume for one job

Recruiters skim. The goal is that a busy person sees the real match in the first few seconds and wants to read on.

## Win the top third

The top third of page one does most of the work, so build it for this posting:

1. **Headline:** the kind of role this is, if they have done that kind of work.
2. **Summary:** two sentences at most. The first one answers the posting's biggest need with their strongest true proof.
3. **First two bullets of the latest job:** the two facts closest to the posting's must-haves. Lead with the result and its number when the master has one.
4. **Skills line:** the tools this posting names that they really have, first.

Then read only the top third and ask: would this recruiter know why this person applied? If not, move things until the answer is yes.

## You may

- Put the most relevant bullets, skills and jobs' details first
- Leave out things that don't matter for this job
- Say a true fact in the posting's own words. If the resume says "answered customer emails" and the posting says "email support", use "email support"
- Rewrite the summary for this role from facts in the master resume
- Set the headline to the kind of role this is, if they have done that kind of work

## You may not

- Add a skill, tool, number, degree, certificate or duty that isn't in `master_resume.md`
- Change a job title, company or date
- Turn "helped with" into "led", or round a number up
- Paste sentences from the posting, or hide keywords in the file

When the posting asks for something that isn't in the master resume, that is a **gap**. Put it in the report. If you think they may have done it, ask. If they say yes, add it to the master resume first.

## Steps

1. List the posting's five to eight must-haves. Mark each one: shown on the resume, true but buried, or gap.
2. Write `resumes/YYYY-MM-DD_company_role.md` in the same shape as the master. Keep it to one page if they have under ten years of experience, two pages at most.
3. Run the fact check:
   `python tools/resume.py check master_resume.md resumes/FILE.md`
   Fix everything under `MUST FIX`. Read each word under `LOOK AT` and make sure the master backs it up. The script only catches what it can see, so also read the two files side by side yourself.
4. Make the Word file:
   `python tools/resume.py build resumes/FILE.md "resumes/Name - Company - Role.docx"`
5. Look at the finished page once, if you can turn it into an image or PDF. No cut off lines, no nearly empty second page.
6. Show them what changed in two or three lines: before, after and why.
7. Offer a recruiter note (below).

## The recruiter note

A short message they can send to the recruiter or hiring manager after applying. Three sentences, under 60 words, in their own voice: the role they applied for, their single best true match with its number, and a simple ask for a chat. No flattery, nothing that isn't in the master resume, and no guessing at names or email addresses. Save it next to the resume as `... - note.txt`. They send it themselves.

> Hi (name), I just applied for the Onboarding Specialist role. I've walked new software customers through setup on about 8 video calls a week, and I wrote the 45 help articles they start with. I'd love 15 minutes to hear what your team needs most.

## Layout

The page is one plain column with normal headings, because application forms read that most reliably.
