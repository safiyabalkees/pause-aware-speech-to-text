# Presentation Pause Practice

A browser-based tool for rehearsing presentations, vivas, and defenses.
It transcribes your speech live and turns silence into **literal blank
space** in the text — not a period, not a timestamp — so hesitation is
visible instead of hidden. Filler sounds (um, uh, hmm, mm, eh) are
highlighted separately, so you can tell "I paused" apart from "I said um."

## Preview

<!-- Paste your screenshot below this line -->


## Features

- **Live speech-to-text** using the browser's built-in Web Speech API — no
  setup, no API keys.
- **Pauses become space, not punctuation.** The longer you go quiet, the
  more blank space prints before your next words.
- **Filler-word detection.** Verbal tics are flagged in italics with their
  own counter, separate from silent pauses.
- **Adjustable sensitivity** — control how much silence counts as a pause
  worth marking.
- **Copy Text button** — copy the transcript, pauses and all, to paste into
  ChatGPT, Claude, or anywhere else for grammar and fluency feedback.

## Usage

1. Open the page (works best in **Chrome** — the Web Speech API isn't
   supported in Firefox or Safari).
2. Click **Start** and allow microphone access.
3. Run through your script normally.
4. Click **Stop**, then **Copy Text** to grab the transcript.
5. Adjust the **Sensitivity** slider if pauses are being marked too
   eagerly or not eagerly enough.

## Hosting on GitHub Pages

This repo's `index.html` is ready to serve as-is:

1. Go to **Settings → Pages** in this repository.
2. Set Source to your main branch, root folder.
3. Save — GitHub will give you a live link at
   `https://yourusername.github.io/reponame/`.

Running it over HTTPS (via Pages) also makes the Copy button more
reliable than opening the file locally.

## Limitations

- Requires Chrome (desktop or Android) for microphone support.
- Needs an internet connection — speech recognition runs through the
  browser's cloud service, not locally.
- Works within the browser only — it transcribes and displays text on the
  page, it doesn't type into other apps.
