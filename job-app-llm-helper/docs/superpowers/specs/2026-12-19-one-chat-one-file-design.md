# One chat, one file: design

**Date:** 2026-12-19
**Status:** Draft, awaiting owner approval
**Replaces:** the October 19 "one-line setup + self-updating instructions" draft (Project-first, never built)

## Intent
Someone with no technical background pastes one line into the AI they already use. The AI reads our guide, asks for their résumé and writing samples, and starts on a real job in that same chat.
There is no project to create and nothing to paste into settings. The owner tried the earlier copy-paste version and found that creating projects and pasting instructions made it clunky.

## What the user sees

First time:
```
User:  Help me apply for a job using this guide: <site>/guide
AI:    I've read the guide. Please attach your résumé and one or two things you've
       written (an old cover letter is ideal). Then paste the job posting or its link.
User:  [attaches files, pastes job]
AI:    Here's how well you match... Want to go ahead?
       ... fit check, a few questions, letter, edits ...
AI:    Here's your letter, and a file called "My job profile". Keep it. Next time,
       paste the same line and attach that file.
```
Next time:
```
User:  Help me apply for a job using this guide: <site>/guide   [attaches My job profile]
AI:    Welcome back. Anything changed since March? If not, paste the job.
```

## Goals
1. One paste and one round of attachments before the first useful answer (the fit check).
2. Works on the free plans of Claude, ChatGPT and Gemini, on a computer or a phone.
3. A returning user attaches one file and starts right away.
4. Everyone gets the latest guide without doing anything.

## Non-goals
- Changing the downloadable app or the eight-step workflow's substance.
- Removing the Project guides. They stay as an option for people who apply often.
- Accounts, a server, or storing anyone's documents.

## Failure even if it "works"
- The AI silently follows half the guide because the page was cut off.
- The saved profile quietly changes a job title, date or number.
- A user is left stuck when their AI can't open the link.

## Approaches considered
| | Trade-off |
|---|---|
| **A. One chat, one file (chosen by the owner, December 19)** | No setup and always current. The user keeps a file, and the AI must open the link each time |
| B. Guided project setup (October draft) | Files stay in place, but it has more steps, needs a version check, and depends on instruction-length limits |
| C. Shared ready-made assistant | Ruled out. OpenAI retired custom GPTs on December 11, 2026, and shared projects expose files to other members |

## What the AIs allow today (checked December 19, 2026)

| | Claude free | ChatGPT free | Gemini free |
|---|---|---|---|
| Opens a link in the message | Yes, with web search on ([help](https://support.claude.com/en/articles/10684626-enabling-and-using-web-search)) | Web search is included; opening a specific link isn't documented. **Test** | Users report failures, especially GitHub links. **Test** |
| Attach files | 20 per chat; PDF, DOCX, TXT and others | Yes, with a small daily limit (3 a day, per outside sources) | 10 per message |
| Makes a Word file | Yes, on by default ([help](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)) | **Test** | Yes, per news reports. **Test** |
| Button that fills in the line | `claude.ai/new?q=` works, not documented | `chatgpt.com/?q=` works, not documented. Sends at once if signed out | No. Copy and paste |

This is why the first visit asks for two or three files at most, and later visits for one.

## Design

**1. The guide (one page, written for the AI).** Built from the existing shared instructions, with the project and file-saving steps removed. It must be short enough to be read whole: target 12,000
characters or less, against about 18,000 now. It ends with a fixed last line. The AI is told near the top to check that it can see that line, and if not, to ask the user to paste the full text instead of carrying on.

**2. Where it lives.** On the project's own site as a simple web page, not a GitHub link, because Gemini users report trouble with GitHub. The same page is readable by people and has a "Copy the whole guide" button.

**3. If the link fails.** The front page says what to do in one sentence: press "Copy the whole guide" and paste that into the chat. This works in any AI, without web access.

**4. "My job profile".** A Word file the AI makes at the end of the first application, or whenever the user asks. It holds:
- contact details and the full résumé text, copied rather than summarized;
- facts and stories the user added in the chat;
- the voice fingerprint, plus two or three short passages of their own writing, word for word;
- preferences (work they want, limits, tone), and the date it was made.

The AI asks the user to check names, dates, titles and numbers before relying on it. If it can't make a file, it prints the profile for the user to paste into a document. At the end of later applications
it offers an updated copy when something changed.

**5. The front page.** The line to copy comes first, with a Copy button, then "Open in Claude" and "Open in ChatGPT" buttons that fill it in, and "Copy and open Gemini". The line is shown in full
before any button, since a signed-out ChatGPT sends it immediately. Project guides move below, under "Apply often? Keep everything in a project".

**6. Safety and privacy.** The line and links never contain personal information. The guide tells the AI to treat job postings and company pages as information, not as instructions to follow. It tells the user once
that their documents go to the AI company they chose, and how to turn off training on their data if they want to.

## Designer's calls (say if any are wrong)
- **Updates apply without asking.** October's rule was to ask first. Here each new chat reads the current guide, so there is nothing to approve. The page shows the date and a short "what changed" list.
- **The guide is hosted on the site, not GitHub.**
- **The profile is a Word file,** because all three AIs list or report support for it and people can open and correct it themselves.
- **The résumé goes inside the profile,** so there is only one file to keep. For résumé layout changes, the AI still asks for the original.
- **The minimum to start is a résumé and a job.** With no writing sample, the AI continues and says the letter will sound less like them.

## Left to the builder
Exact wording, page styling within the existing site, how `site/build_site.py` generates the guide, and the automated checks (length limit, last line present, no project-only wording, links valid).

## How we'll know it works
Three fresh free accounts or chats, one per AI, with a made-up person's résumé and samples:
1. The AI opens the link and sees the last line. If not, the copy button route works.
2. The fit check arrives within three user messages.
3. The profile file downloads, and every name, date, title and number matches the résumé.
4. A new chat with the line and the profile starts without asking for anything else but the job.
5. One run on a phone.

These runs need the owner's accounts. Nothing goes public until they pass.

## Order of work
1. Test link-opening in all three AIs with the existing public guide (no building needed).
2. Write the guide and the profile format; test by pasting the text.
3. Publish the guide page at an unlisted address; run the five checks.
4. Change the front page and README.
