# Padhai Saathi backend

An offline-first tutor for Classes 3 to 5 in Marathi-medium government schools. When a child writes
47 + 38 = 715, a quiz app says "wrong". This backend finds out **why**: the child does not yet turn ten ones
into a new ten. It then gives the teacher a small group and a 15-minute plan for tomorrow.

It runs on one laptop. It makes no network calls and uses no AI model.

## Run it

Needs Python 3.12. Run everything from this folder. If FastAPI is not installed yet, run
`pip install -r requirements.txt` once while online.

| What | Command |
|---|---|
| Two-minute demo on synthetic children | `python -m padhai.demo` |
| Tests (one to two minutes) | `python -m unittest discover -s tests` |
| How often is the diagnosis right, on synthetic children? (about two minutes) | `python -m padhai.benchmark` |
| Check the content pack | `python -m padhai.admin check-content` |
| Make a class and get its teacher token | `python -m padhai.admin create-class` |
| Lost teacher token | `python -m padhai.admin list-classes`, then `reset-teacher-token C-XXXXXX` |
| Tablets: list, block | `python -m padhai.admin devices C-XXXXXX`, `revoke-device T-XXXXXXXX` |
| Erase a child from the laptop | `python -m padhai.admin erase L-XXXXXX` |
| Delete a class and every child in it, for good | `python -m padhai.admin delete-class C-XXXXXX` |
| Start the server, this laptop only | `python -m uvicorn --factory padhai.api:create_app --no-access-log` |
| Start the server for tablets on the same Wi-Fi | the same, plus `--host 0.0.0.0` |

A tablet cannot reach `127.0.0.1`, which is the laptop itself. With `--host 0.0.0.0`, tablets use the laptop's
own address (`ipconfig` shows it), for example `http://192.168.1.5:8000`. **This is plain HTTP: anyone on that
Wi-Fi can read tokens and answers.** Use synthetic data only, or put HTTPS in front. `--no-access-log` matters
because addresses contain learner codes, which would otherwise pile up in the log.

Data is saved in `data/padhai.db`. Set `PADHAI_DB` to use another file. If Marathi looks broken in an old
Windows console, use Windows Terminal.

## How it works

```
tablet --answers--> sync.py --> SQLite (append-only events)
                                   |
                                   v   replayed in one fixed order, never stored as a score
                    learner.py  (how likely is it that the child knows each skill?)
                                   |
                    diagnosis.py (which earlier step is the real problem?)
                       |                                |
                 next_item.py                      teacher.py
              (question that tests it)     (heatmap, groups, 15-minute plan)
```

| File | Job |
|---|---|
| `content/*.json` | 16 skills, 94 practice questions, 36 misconceptions, 16 lesson cards, 2 pilot forms |
| `padhai/content.py`, `expressions.py` | Load the pack, recompute every maths answer, refuse a bad pack |
| `padhai/learner.py` | The order of answers, the status of each skill, and Bayesian Knowledge Tracing for the heatmap number |
| `padhai/diagnosis.py`, `next_item.py` | Root cause and next question |
| `padhai/benchmark.py` | Synthetic children with a known truth, to measure the diagnosis |
| `padhai/sync.py` | Accept events in any order, any number of times |
| `padhai/ask.py`, `safety.py` | Find a lesson card; spot a child who may be unsafe |
| `padhai/teacher.py` | Teacher view |
| `padhai/pilot.py` | Pre/post statistics |
| `padhai/registry.py`, `db.py` | Classes, tokens, consent, erasure, storage |
| `padhai/api.py`, `admin.py`, `demo.py` | HTTP API, laptop commands, demo |

**Diagnosis.** Each wrong option is tagged with the mistake that produces it.

- *Naming a misconception* takes at least 3 sightings, on 2 or more questions, in at least 60% of the recent
  questions that offered that trap. If the child's other answers look random, it takes 4. After a tagged mistake,
  the next question sets the same trap again.
- *Weak or secure.* From the latest 6 answers on a skill. Weak: at least 2 wrong and at most half right. Secure: at
  least 2 answers and 75% right. An open misconception also keeps its skill weak.
- *Finding the root.* The engine walks back from each failing skill to the earliest weak one. Only a secure skill
  stops the walk. One right out of two does not.
- *How sure.* `likely` names the skill to check next. `strong_evidence` means every step just before the root is
  secure, and the root itself has at least 3 wrong answers and 60% wrong, or a named misconception. The teacher is
  still asked to confirm it with the child. `may_be_guessing` means that after 12 or more answers they are still close
  to random, so no cause is named. Between 8 and 11 such answers we say `not_enough_evidence` and ask easy questions.
- *Only what was taught.* A child is never asked, or said to have a gap in, a topic above their class. The teacher can
  also mark this year's topics that are not taught yet (`PUT /v1/class/not-yet-taught`, empty at first). What builds
  on a marked topic waits too. Old answers on such topics are kept and shown as `not_taught_yet`.
- Separate problems stay separate (`other_roots`), and a misconception is shown only with a root it belongs to.
- Every diagnosis lists the event ids behind it. The walk crosses subjects: a word problem can fail because of
  reading.

**Sync.** Events carry a UUID made on the tablet. The state is always recomputed from the whole set, sorted by
one rule, so late, shuffled or repeated delivery cannot change it. Each tablet numbers its answers (`sequence`), and that
number, not the clock, orders the answers of one tablet. So it does not matter how they were split into batches or
whether the clock was changed in between. Answers from different tablets are merged by time. The database uses a
write-ahead log, so teachers can read while tablets write. If a lock lasts too long the reply is 503 with `Retry-After`; send again.

## How often is the diagnosis right?

**On synthetic children only. No real child has been tested.** Each pretend child has a known gap or wrong habit in
something their class has been taught. This checks our rules against our own assumptions about how children answer.

"Plain" children answer at random when they lack a skill and slip now and then. "Messy" ones prefer a letter, tire, and
show a habit only two times in three. We chose the rules on other random seeds. The output below uses held-out seeds.

```
SYNTHETIC CHILDREN. Not pilot data, and not evidence about real children.
Seeds: held-out. 360 pretend children in each group, Classes 3 to 5.

PLAIN CHILDREN
percent of children, after N questions         8    12    15    20    30
One missing skill: exact root named           29    51    61    68    73
   simple rule: lowest score                  46    54    57    58    60
   simple rule: earliest weak                 54    74    79    84    90
   earliest weak + our guessing check         27    50    62    68    75
   ours, questions in a fixed order            4    14    26    45    59
   earliest weak, fixed order                 14    29    43    60    75
   when a root is named, it is right          72    81    86    89    91
   reaches 'strong evidence'                  19    37    50    64    76
   when 'strong evidence', it is right        93    92    92    93    92
   wrongly told 'may be guessing'              0    27    19    18    14
   a misconception is wrongly named            4     7     6     7    10
One misconception: named correctly            36    54    63    69    77
   when one is named, it is right            100   100   100   100   100
Random guesser: any root named                 5     3     4     5    12
   'strong evidence' (false)                   3     2     3     5    12
   a misconception named (false)               3     1     1     3     7
   told 'may be guessing'                      0    97    96    95    88
   simple rule: earliest weak                100   100   100   100   100
   earliest weak + our guessing check          2     2     2     2     6
Strong child: any root named (false)           9     7     5     6     2
   'strong evidence' (false)                   1     1     0     0     0
   simple rule: lowest score                  58    75    85    92    98
   simple rule: earliest weak                  9     7     5     6     1
Careless child: any root named (false)        24    25    25    18    17
   'strong evidence' (false)                   4     5     8     3     3
   simple rule: earliest weak                 30    28    24    18    13
On track, late topics marked: root named       2     3     2     1     0
   'strong evidence' (false)                   0     1     0     0     0
On track, topics NOT marked: root named       37    78    81    85    89

MESSY CHILDREN
percent of children, after N questions         8    12    15    20    30
One missing skill: exact root named           19    37    47    53    54
   simple rule: lowest score                  33    43    46    47    49
   simple rule: earliest weak                 41    57    64    70    74
   earliest weak + our guessing check         18    36    48    55    60
   ours, questions in a fixed order            4     9    20    32    47
   earliest weak, fixed order                 11    20    32    42    60
   when a root is named, it is right          57    70    77    78    75
   reaches 'strong evidence'                  10    24    37    49    55
   when 'strong evidence', it is right        86    86    85    84    81
   wrongly told 'may be guessing'              0    27    21    17    15
   a misconception is wrongly named            2     4     6     5     5
One misconception: named correctly            25    38    39    42    42
   when one is named, it is right            100   100   100    99   100
Random guesser: any root named                 5     2     2     3    10
   'strong evidence' (false)                   4     1     2     2     9
   a misconception named (false)               2     1     1     1     4
   told 'may be guessing'                      0    98    98    97    90
   simple rule: earliest weak                100   100   100   100   100
   earliest weak + our guessing check          3     1     2     2     6
Strong child: any root named (false)           9    10     9    14    16
   'strong evidence' (false)                   1     0     2     1     2
   simple rule: lowest score                  55    74    87    96   100
   simple rule: earliest weak                  9    10     8    12    11
Careless child: any root named (false)        21    25    29    38    57
   'strong evidence' (false)                   4     5     7    10    13
   simple rule: earliest weak                 26    29    29    36    44
On track, late topics marked: root named      12     9     7     5     1
   'strong evidence' (false)                   1     1     0     0     0
On track, topics NOT marked: root named       34    75    78    86    93
```

What this says, including what is not flattering:
- **Our walk back does not find the missing skill better than a simple rule.** The simple rule is "the first skill in
  learning order with at least 2 wrong and at most half right". With our guessing check added it finds the same number
  (after 15 questions, 62% against our 61% for plain children, 48% against 47% for messy ones). Without the check it
  finds more (79% and 64%), but it also accuses every random guesser.
- **What helps most is which question comes next.** With the same diagnosis but questions in a fixed order, the root is
  found for 26% instead of 61% after 15 questions. The simple rule also does much worse in a fixed order (43%).
- What the walk back adds is the explanation, the separation of two unrelated problems, the next step to check, and the
  difference between `likely` and `strong_evidence`.
- `strong_evidence` is right about 9 times in 10 for plain children and 8 to 9 in 10 for messy ones. Careless children
  get it wrongly in 3% to 13% of cases. An earlier version gave it to 12% to 47% of them. The price: after 15 questions
  about 7 to 10 fewer in 100 children with a real gap reach it.
- Careless children are still often told they have some gap, mostly as `likely` (17% to 57%). Keep sessions short, and check with the child.
- A child with one deep gap can look like a guesser. After 12 questions about 1 in 4 is told "may be guessing", and 1 in
  7 after 30. After 8 questions we no longer say it. That is patience, not a better diagnosis: no more roots are found.
- **If the teacher does not mark a topic that has not been taught yet this year, the engine calls it a gap** for about 8
  in 10 on-track children. Topics above the class are left out without any marking.
- A misconception that belongs to an advanced skill can take more than 25 questions to surface.

## API

Send `Authorization: Bearer <token>`. T = teacher token, D = device token.

| Method and path | Who | Purpose |
|---|---|---|
| GET `/v1/health` | anyone | Status and content version |
| GET `/v1/content` | T, D | Content pack for offline use, without the pilot forms |
| GET, POST `/v1/class/devices` | T | List tablets / add one; its token is shown once |
| DELETE `/v1/class/devices/{device_id}` | T | Block a lost tablet |
| GET, POST `/v1/learners` | T, D / T | List codes / add a child (`{"grade": 4}`) |
| POST `/v1/learners/{code}/consent` | T | Record guardian consent |
| DELETE `/v1/learners/{code}` | T | Erase a child; also used when consent is withdrawn. 202 instead of 204: see Privacy |
| GET `/v1/learners/{code}/diagnosis` | T | Root cause and evidence, optional `?subject=` |
| GET `/v1/learners/{code}/next-item` | T, D | Next question, `?subject=maths` or `reading` |
| POST `/v1/sync` | D | Up to 200 events, one result for each |
| POST `/v1/ask` | T, D | `{"question": "..."}` gives a cited lesson card |
| GET, PUT `/v1/class/not-yet-taught` | T | Topics of Class 3 and up not taught yet this year: `{"skills": ["m_division"]}` replaces the list |
| GET `/v1/class/heatmap`, `/groups`, `/plan`, `/quiet` | T | Teacher view |
| GET `/v1/pilot/forms/{pre or post}` | T, D | Fixed test form |
| POST `/v1/pilot/submissions` | T | Save one form. The pre form must come before the first practice answer |
| GET `/v1/pilot/report` | T | Gain, 95% interval, effect size, losses, warnings |

A sync event has exactly these fields: `event_id`, `learner_code`, `item_id`, `chosen_option`, `occurred_at`
(with a time zone) and `sequence`. The tablet counts `sequence` up from 1 over all its answers and never uses a number
twice. A tablet sends only its own answers. If its storage is wiped, add it again as a new tablet. Add `sent_at`, the tablet's own clock at the moment of sending, next to `events`: the server uses
it to correct a clock that is more than 10 minutes wrong. Without it, answers from the future are refused for now
(`clock_in_future`). The reply has `server_time`. A rejected event has a `reason` and `retry`; keep events with `retry: true` and send them later.

## Privacy

- Children have random codes. No table or request has a field for a name, phone number, Aadhaar or free text.
  The teacher keeps the name-to-code list on paper.
- No answer is accepted before guardian consent is recorded.
- Erasing a child deletes every row about them, overwrites it, empties the write-ahead log, and then looks for the
  code in the raw bytes of both files. If another request is still reading, the reply is 202
  `erased_cleanup_pending`: the rows are gone, and the old bytes go when the last open request ends. The
  erasure log keeps only the class, the date and who did it (teacher or admin).
- A tablet token can list the class's learner codes and whether consent is recorded, ask for any child's next question,
  and send answers for any child in its class. Children share tablets, so it has to. It cannot see a diagnosis, submit a
  pilot form, or reach another class. Block a lost tablet at once.
- Tokens are stored as hashes, belong to one class and expire after a year.
- Questions typed into Ask are never stored, logged or repeated back.

## What is real, and what is not

**Real and tested:** everything in the tables above.

**Not built yet:**
- The tablet app. The diagnosis runs on the laptop, so a tablet away from it can only store answers.
- Any AI model. Ask looks up lesson cards. `Composer` in `ask.py` is where a small on-device model could go.
- Speech, handwriting, other languages, and a review tool for teachers.

**Known limits:**
- **No child has used this and there are no pilot results.** All demo data is synthetic.
- The content is a student draft. It is not reviewed or approved by any teacher or education body.
- The learner model's numbers are uncalibrated defaults. "Strong evidence" means our rules were met,
  not that a teacher agreed.
- Answers are multiple choice, so a guess can look like a misconception. See the benchmark for how often.
- The safety check is a keyword list and misses many phrasings. It covers Marathi, Hindi and English. **Expect it to
  miss about half of new messages.** That is from our only fair check: 25 new unsafe messages, 13 caught, with an earlier
  version. Version 0.3 adds five kinds (called somewhere alone, secrets, marks on the body, put out of the house, child
  labour). The AI assistant that wrote these patterns also wrote 40 test messages just before. The old list caught 0
  of them and the new one catches all 40, but one author wrote both, so this does **not** show better recall on real
  messages. No child-protection professional has seen either. Every Ask reply also gives 1098. The check
  over-reacts to some harmless sentences, such as "I am afraid of ghosts".
  Nobody is alerted automatically, on purpose: the unsafe person could be a teacher or parent. A child-protection
  professional must review this before real use.
- If a child uses two tablets, their answers are merged by the corrected clock times. If one of those clocks was changed
  between answering and sending, the two tablets' answers can be interleaved wrongly.
- The server speaks plain HTTP. On a shared Wi-Fi network, put HTTPS in front of it before using real data.
- There is no rate limiting, so a faulty or hostile tablet can slow the laptop. There are no CORS headers, so a web
  app served from another address cannot call this API from a browser.
- The database file is not encrypted. Use disk encryption (BitLocker) on the laptop. Backups are not erased for you.
- The pre and post forms have one question on each of the 16 skills, 12 maths and 4 reading. One question per skill is
  coarse, and Class 3 children also meet Class 4 questions. The forms have not been checked for equal difficulty. A tablet
  can deliver older practice answers after the pre form was saved; the report counts such children. Erased children
  disappear from the count of children lost.
- The pilot interval treats children as independent. Children in one class share a teacher, so the true uncertainty is
  larger. The report says so. It also refuses a post form without a pre form.
- Practice questions repeat after 5 to 10 per skill, so a child may remember an answer.
- Never change the meaning of a published question, skill or misconception id. Give a changed question a new id,
  and keep old skill and misconception ids, because saved answers refer to them.
