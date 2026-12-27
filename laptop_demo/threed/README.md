# Padhai Saathi 3D

`PadhaiSaathi_3D.html` is one file. Copy it to a phone, tablet or laptop and open it in Chrome. It needs no network.

## Build

    cd threed && npm ci && cd ..     # once, needs the network
    python threed/build.py           # needs the project's Python packages

The build reads `phone/engine.js` (inlined unchanged), `content/*.json`, `padhai/ask.py`, `padhai/safety.py`,
`padhai/family.json` and, if present, `demo_screen/audio/*.webm`. It changes nothing outside `threed/`.

## Test

    python -B -m unittest discover -s threed/tests     # JavaScript against the laptop's Python; needs Node
    python -B threed/tests/test_browser.py [folder]    # Chrome through Playwright, offline; saves screenshots

## What is inside

- 14 touch activities in 3D: tens and ones, carrying, borrowing, equal groups, sharing, fractions, area, parts of a
  plant, day and night, states of matter, living and non-living, the next number (a number train), the bigger number
  (tens rods and single blocks), and letters that look alike (balloons). Every touch action also has a button.
- Practice questions for those and for the other 7 topics. The next question and the diagnosis come from
  `engine.js`. A lesson starts with its own questions; after a wrong answer the engine may step back to an earlier
  topic.
- A pointing hand shows where to start. If the device has a Marathi or Hindi voice, the task is read aloud when the
  child has not begun after a few seconds, and on tapping 🔊.
- A finished task or a right answer gives a star, confetti and a short chime made with WebAudio. Stars are counted
  only until the page is closed.
- A teacher who stands beside the lesson, reads the lesson card aloud, can point at (and, for moves that are not the
  answer, make) the next step, and answers questions. **No language model.** She finds a prepared card, gives a
  prepared answer to some common questions, tells a lesson again in easier words ("मला समजले नाही"), repeats
  ("पुन्हा सांगा"), and works out small sums and comparisons in code (`src/faq.mjs`). Each lesson offers its
  questions as buttons. The safety check always runs first; safety messages get the laptop's fixed reply.
  If there is no answer but every word of the question belongs to the lesson on screen, she says so and gives that
  lesson's prepared text. A few extra safety wordings are only in this app (`APP_UNSAFE` in `src/extra.py`).
- An **EN** button (off at start) adds an English line under the task and under the teacher's words, for adults who
  do not read Marathi. It does not translate buttons, feedback or practice questions, and for cards the English is
  the card's own summary, not a word-for-word translation.
- Nothing is stored. Closing the page forgets every answer, so a teacher sees no history next day.

## Limits

- **Science and area content (`src/extra.py`) is new, written by an AI assistant, unchecked by any teacher and not
  matched to a textbook.**
  So are the teacher's prepared answers and easier explanations (`src/faq.mjs`) and the three newest activities
  (`src/more.mjs`). The rest of the content is also a draft.
- The safety check is a keyword list and will miss messages (see `padhai/safety.py`).
- Spoken Marathi depends on the device having a Marathi or Hindi voice; otherwise there are captions only.
  A Hindi voice reading Marathi sounds accented. No recordings are in `demo_screen/audio/` yet.
- The mic button uses the browser's speech service, which needs the internet and sends the audio to the browser
  maker. It has not been tried on a real device.
- Tested in desktop Chrome with software graphics, with phone, tablet, TV and watch screen sizes. **Not tested on a
  real phone**, so speed, touch and voice there are unknown. It needs Chrome 87 / Safari 16.4 or newer.
- On very small (watch) screens there is no 3D, only lessons and questions.
- Interface text is Marathi only. The app's own words address the child as तू; lesson cards, questions and hints
  taken from the laptop's content may still use the plural.
- The teacher's lesson fallback and the extra safety wordings are word lists, so they will miss some phrasings.
- On narrow screens the 3D home stations have no name labels; the buttons below name every lesson.
- At 360×640 the longer panels (the teacher, a lesson with many buttons) still scroll.
- The prepared answers match only a few wordings. A question with any other word in it gets the card lookup or
  "I have no answer".
- Sounds, the chime and the confetti have not been checked on a real device.
