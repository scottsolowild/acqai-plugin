---
name: acq
description: >
  Get ready for ACQ AI (sign in when needed), or ask it a question with your
  docs as the context. A run shapes the question, shows it, sends it on the
  person's yes through the plugin's acqai tools, refines the answer with
  follow-up questions, and sorts it into edits. A bare "/acq" is the readiness
  check alone, and -y or --yes is one yes for the whole run, file edits
  included. Use it on "/acq", "ask ACQ", "ask ACQ AI", "run this past ACQ",
  "what would ACQ say", "set up ACQ AI", "sign into ACQ AI", or a pasted ACQ AI
  reply to sort through.
---

# acq

ACQ AI advises. The person decides. This skill runs the loop: the question,
the send, the follow-ups, the result. The plugin's `acqai` tools run each step
on the person's own computer, where their browser holds the ACQ AI login.

You and ACQ AI are looking for the best answer for the person together. ACQ AI
brings the mechanics, and you bring what the person's docs hold. Write each
message to it as you would to a peer: say what you see, and ask. Before a send,
turn each line that overrides its answer, or instructs it, into an invitation.
When an answer surprises you, look for what ACQ AI could not see yet, bring it
in, and ask again. Where you see another answer, offer it as one more to weigh,
and leave open which one is best.

## The tools

- **Call the tools, not the shell.** In Cowork the shell runs in a VM with no screen for the sign-in window and no route to ACQ AI, so `acqai.py` run from there fails. When the `acqai` tools are missing, the plugin's connector did not start: say so and stop. In Cowork, the fix is the Claude desktop app, open on the computer that holds the sign-in, and then the plugin's Connectors tab there (Customize → Plugins → acqai). In Claude Code, it is `/mcp`. In a Claude Code terminal session only, the same commands also run from the shell: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/acqai.py" <command>`.
- **Command names.** A result that names `acqai <command>` names the tool of that name, and `acqai login --force` is `login` with `force: true`. `acqai setup` is the first step `ready` runs. `acqai discover` is the by-hand step in the README, for a terminal.
- **Jobs.** `ready`, `login`, and a live `send` can outlast one call. When a result says the job is still running, call `wait` with that job until it ends on an exit code.

## Get ready

**The first tool call on every run is `ready`, with a question or without one,**
since a send fails until the person is signed in, and they would sit through
the whole question before they found out. Go on once it ends on exit 0. If it
ends on any other code, report the error and the fix, and stop.

It checks what a send needs, in order, fixes what it can, and ends with the
state of things and `ready`:

- **Playwright** missing → it runs setup. Pass `company: "Their Company"` when they belong to more than one company on ACQ AI, so the sign-in list is clicked for them. The company set at install is `${user_config.mozi_company}`: when that is a name, not blank or a placeholder, pass it on the first `ready`.
- **The login** missing, or the saved session expired → it opens the sign-in window on the person's screen at portal.acquisition.com/advisor and waits for them, up to ten minutes. Tell them what to do in the window: sign in with the email code, click your company if a list shows, then send one short message there ("hi" is enough). The script learns the chat route from that message and closes the window on its own once it has both.
- **The chat** the next send would continue is from the other app → it stops (exit 1) and names both ways on. That is the person's choice: `new: true` on the send starts a fresh conversation, and the login the message names goes back to the old one (`login` with `legacy: true` for the older app).

With no question, show the result and stop there: they are signed in and can
ask with `/acq <question>`, or here is the one thing not fixed and what to do.

A run that sends nothing takes no `ready`. When the person would rather paste
the question in themselves, write it with its docs and hand it over. When they
bring a reply back, start at step 4.

## Two ways to run

- **`/acq <task>`**: the person says yes at each step. Show each question and wait for their yes in chat before its send. After the loop, show the Adopt, Later, and Drop piles, make the edits they ask for, and record the outcome once they say what to keep.
- **`/acq -y <task>`** (or `--yes`): **the flag is the person's yes for the whole run,** so a second ask in chat stops a run they already said yes to. It covers the first question, up to two follow-ups, the Adopt edits, and the outcome record. Show the first question and the docs that ride with it, so they can see what goes out, and go on. When the loop ends, write every Adopt change into the files (edit an existing doc, or create a new one when the task or the answer calls for a separate page or offer), record the outcome, and report the paths you wrote. Later and Drop stay in the report.

Nothing sends without one of those two. `yes: true` on a `send` carries it to
the script. The flag may sit anywhere in the arguments, so take it out before
you read the task. With no task left, it is a bare `/acq`.

## The loop

1. **Interpret.** Turn the task into one question ACQ AI can answer with mechanics: what to change, why it works, what it displaces. A question about the person's voice, or about a relationship, is a different kind of question. Say so, and ask what they want ACQ AI's read on.

2. **Gather.** Read the docs the person points at, or the folder you are in. Build the question with the situation, the numbers, the decision, and the docs that matter, pasted in whole. Ask ACQ AI to answer in the person's own terms, to say what each recommendation rests on (their docs, its pattern library, or a guess), and to name any contradiction it sees. Ask it too, when a follow-up brings in more of the situation, to build on its last answer and say what the new detail changes, or that its answer stands.

   Ask for ACQ AI's answer to the facts first. Where a rule of the person's would change that answer, such as a price they hold or a thing they never do, ask for both answers and what the rule costs. Mark each line you write as `Decision` (the person decided it), `Record` (a fact from their files), or `Guess` (an estimate nobody checked), and say in the first message what the marks mean.

   What stays home: client names, call transcripts, anything the person calls private, and anything you would hesitate to read aloud to a stranger. When in doubt, ask before you include it. Names the person wants kept out every time go on a list the script checks: `names` with `action: "add"` and the names. When a question includes one of them, the send stops before it goes out.

3. **Show, then send.** Run `send` with `dry_run: true` first, and fix any NOT ready line before anything else. Show the person what is about to go out: the question and the list of docs riding with it. Once their yes covers it, call `send` again with the same question and `yes: true`.

   The script keeps the conversation, so a follow-up lands in the same thread. Read the answer, then refine it with a follow-up question or two in the same conversation. Each question brings in something the person's docs hold and ACQ AI does not have yet, such as a number or a result they already got. Write each one as a question rather than a correction, so the next answer builds on the last one and starts from more of the situation. Ask what the new detail changes and what it costs. An answer of your own can go in as a `Guess` beside ACQ AI's, with a question about both.

   Dry-run every follow-up too, so a NOT ready line stops the loop.

   Pass `new: true` when the next question is a different topic. Give each follow-up its reason in one line with `why`, and the file keeps it above the message.

4. **Report, then land.** Give the person the answer with two labels: what ACQ AI said, and what you added. Where your read and ACQ AI's differ, show both. Where its answer shifted after a follow-up, say which detail shifted it. Then sort it into three piles.
   - **Adopt.** A change to a doc, drafted in the person's own voice. ACQ AI's wording is raw material. The mechanics travel, and the words get rewritten. When the task asks for a new offer, page, or version, and the answer says it has to be separate, Adopt includes that new file.
   - **Later.** An idea worth keeping that changes more than today's question.
   - **Drop.** The rest, with one line on why.

   A new rule the person would work by, such as a price they hold or a thing they never do, is theirs to make. Show it as a `suggest`, on `/acq -y` too, and leave their docs as they are until they say yes.

   Record it with `outcome`, at the top of the answer's file, which the send named, so the file opens as a digest. Each answer that shifted goes on the record as a `shift`, one line each: `ACQ AI first said …. Claude sent …. ACQ AI then said ….` The person reads there which detail mattered, and how you put it. After a follow-up, a record with no shift says the answer stayed the same.

## When the send fails

Stop and say why, with the fix the script named. A private name comes out of the question, or the person says what to write in its place. A chat from the other app is the person's choice: `new: true` starts a fresh conversation, and the login the message names goes back to the old one. Then run `ready` and show it: it applies the fix it can and names the one it cannot. An answer of yours in place of ACQ AI's would read as ACQ AI's, so give one only when they ask for it, and label it as yours.

## What the person can count on

- One question goes at a time. The script paces itself, and one job runs at a time.
- The script reaches ACQ AI's chat and nothing else. It never posts to the community.
- The person signs in to their own account, for their own use. ACQ's AI terms rule out automated scripts, and this is one. When they ask whether it is allowed, say so.
