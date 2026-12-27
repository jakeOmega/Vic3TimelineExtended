# Translating the 1946 start

Read the main mod's brief for your language first (`i18n/<language>/BRIEF.md`): its job description, markup rules, grammar and voice all apply. This page adds what is particular to the companion mod **Late Start 1946**, which begins the game on January 1, 1946, and follows real events to about 1955.

## People, places and institutions are real

- **Use the name your language's history books and newspapers use**, never a letter-by-letter version of the English: Cairo, Formosa, the Arab Legion, the Berlin Airlift, the Fourth Republic, the Long Telegram. A treaty, law, plan, party or doctrine with an established name in your language takes that name.
- **Write people as your language writes them.** Languages in the Latin alphabet keep Western names as they are and use their own transcription of Russian, Arabic, Greek, Bulgarian and Asian names (German *Chruschtschow*, Spanish *Jruschov*). Russian, Chinese, Japanese and Korean use the established rendering (Хрущёв, 赫鲁晓夫, フルシチョフ, 흐루쇼프). Chinese, Japanese, Korean and Vietnamese people get their real characters or their own-language names, not a rendering of the romanized sound.
- The glossary's MOD TERMS settle the names that recur. Use them exactly, inflected as your grammar needs.
- **The period's own words stay.** Burma, Ceylon, Malaya, Transjordan, the Gold Coast, Dutch East Indies: use your language's name of that time, not the modern country's. Quoted speakers may say things the government would not.
- Don't add, correct or explain history, and don't soften it. If the English looks wrong, translate it and say so in your report.

## What the lines are

- `.t` is an event's title, `.d` what the government is told, `.f` a flavor text, `.a` to `.e` the options. "We" is the government of the country that sees the event; `.d` usually says which one that is. If it matters and isn't clear, look for the event's id in `companions/late_start_1946/events/`.
- **The flavor texts are small pieces of writing**: a letter, minutes, an inventory, an overheard conversation, a telegram. They are dry, plain and often funny by understatement. Write what a good author in your language would: the form's own conventions (how a letter opens, how minutes are kept), short sentences where the English has them, a joke that lands. Never add an exclamation, a moral or a flourish that the English lacks. Period speech, no slang from after 1960.
- **Options** are something a minister would say in that meeting. Keep them as short as the English.
- **`# CONTEXT:`** above a line is not text to translate. It says where the line is used: the event and option that gives a modifier, the full name and country of the person whose first or last name it is. Read it before you translate a short label. "Number 42" is a baseball shirt, "Eighty Days" a court order, "The Super" a hydrogen bomb.
- A key ending in `_first`/`_last`, or a single name such as `te_late_start_li`, is half of a person's name. The game joins the halves. If several people share it, choose what fits all of them.
- A warship's name keeps its Latin letters and prefix (HMS, USS) in Latin-alphabet languages, and follows your base game's habit in the others.
- `_tt_` lines are tooltips: precise, impersonal, with the figure and the time exactly as the English has them.

## Dates, money and measures

Write dates and times as your language does ("August 15" is „15. August“, «15 de agosto», 8月15日). Keep the measures and currencies the English uses; convert nothing.
