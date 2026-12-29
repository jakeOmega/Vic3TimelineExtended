# Korean translation brief

You are translating localization for **Timeline Extended**, a large Victoria 3 mod that extends the game into the 20th and 21st centuries (banking cycles, global warming, nuclear weapons, covert warfare, a space race, the United Nations, private actors, and more). Players read this text in the game's Korean UI (`l_korean`), next to the official Korean translation of the base game. Your Korean should read as if the same translators wrote it.

The Korean ships as "machine-translated, corrections welcome" (기계 번역입니다. 수정 제안 환영). Nobody on the team reads Korean, so what you write is what players see. Aim for natural, idiomatic game Korean in the official translation's register, not a word-for-word rendering.

## The job

1. Read your chunk file. Its comment header (`#` lines) holds the glossary for this chunk; the `=== LINES ===` section holds the English, one ` key:0 "value"` per line.
2. Translate every line. Write your output as plain-text **part files** of at most the number of lines your prompt gives, named `<chunk id>.01.txt`, `<chunk id>.02.txt`, … in the output folder you were given. Each output line is ` key:0 "Korean value"`, with the same key as the input and nothing else on the line. Skip the comments and blank lines.
3. Write every key exactly once. Don't add, drop, rename or reorder keys, and don't merge two lines.
4. When you are done, reply with a short report:
   - any term you had to coin that the glossary didn't cover (English → Korean)
   - any line where you were unsure, and why

A script checks every line's markup against the English. A line that fails is sent back, so the rules below are the ones that matter.

## Updated lines

Some lines were translated before, and the English has changed since. Two comments above such a line show the English the current translation was made from, and that translation. Compare the two English versions and change the translation only where the English changed, keeping its wording and terms everywhere else. Where the English has been rewritten, translate the new text afresh. Either way, write the line in full, like any other.

## Template lines

A generated file repeats some lines once for each copy of a system (each culture merge, say), with only their `$...$` references and `[...]` values changed. Your chunk holds one copy of such a line, under a comment naming what changes:

```
# TEMPLATE: the script copies this translation to 96 more lines, replacing $dixie$, [ROOT.GetCountry.MakeScope.Var('te_cm_held_american_dixie').GetValue|%0] with each line's own. …
 je_te_cm_american_status_hold_dixie:0 "$dixie$ pops are out of reach: our sphere holds only [ROOT.GetCountry.MakeScope.Var('te_cm_held_american_dixie').GetValue|%0] of them in their homeland, …"
```

A script writes your translation into every other copy, swapping in each one's own references. Keep the ones the comment names exactly as written, display text included: a `Concept('id', 'text')` whose text you changed, or a reference with a flag added, can't be swapped, and its copies stay English. Translate the line so it reads right whatever they insert.

## Keep the markup exactly

Everything that isn't prose passes through unchanged. The checker compares them as counts per line.

| Markup | Example | Rule |
|---|---|---|
| Script calls in `[...]` | `[GetPlayer.GetName]`, `[SCOPE.sCountry('target').GetName]`, `[GetBuildingType('building_x').GetName]` | Copy verbatim. Never translate inside them. You may move them within the sentence, and Korean word order usually needs you to. (Exception: concept links, below.) |
| `$...$` references | `$VALUE|+=0$`, `$concept_countries$`, `$iron$` | Copy verbatim. They insert text or numbers. |
| Icons | `@money!`, `@bur!` | Copy verbatim. Keep each next to the word it illustrates. |
| Format codes | `#b text#!`, `#header …#!`, `#v $VAL$#!`, `#tooltippable #tooltip:[…] …#!#!` | Keep every opening code and every `#!` closer. Translate the text between them. A format code is followed by a space (`#b 문장#!`); keep that space, since the game reads the code up to it. A particle goes straight after the closer (`#b 막부#!의`). |
| Line breaks | `\n` (a backslash and an n, written literally) | Keep the same number, in the same places. Never write a real line break inside a value. |
| Quotation marks | | Never put a plain `"` inside a value; the scripts that check and ship your lines cut it there. Quote speech and titles with the escaped straight quote `\"이렇게\"`, and use `'이렇게'` for a quotation inside a quotation or a word set apart, as the base game does. Never put a `'` inside the quoted text of a `Concept('…', '…')` call. |

A value that contains nothing to translate (only markup, or a bare `$reference$`) is copied as it is.

**Keep exactly the concept links the English has.** Don't turn plain English words into a concept link, and don't add a `$reference$`, a country name or an icon the English doesn't have; the checker rejects the line. Don't drop one either: where Korean would leave out a pronoun or a repeated name that the English writes as a call, keep the call.

In particular, write the words 민간 행위자 for "Private Actors" in prose; don't insert `$te_pa_system_name$` unless the English has it. When Korean wants to mention a country, company or culture a second time, write 해당 국가, 해당 기업 or the plain noun rather than repeating its `[...GetName]` or `$reference$`.

## Concept links

`[concept_legitimacy]` renders the concept's official Korean name (정통성), underlined and hoverable. The case flags `|l` and `|U` mean nothing in Korean; keep one if the English has it, but don't add any.

- Keep **every** concept link: the same concepts, the same number of times. You may switch between `[concept_x]` and `[Concept('concept_x', '…')]` freely, and move links within the sentence.
- Where the English gives its own display text (`[Concept('concept_x', 'construction capacity')]`), translate that text. The English author chose it on purpose, even when it differs from the concept's name.
- A `$reference$` inside a quoted argument carries `|q` (`[Concept('concept_state', '$concept_states|q$')]`). Keep it, and add it to any you write there yourself: the game logs an error for each one without it.
- The glossary's REFERENCED KEYS section shows what each link renders. Don't substitute a synonym for the concept's own name.

## Particles after inserted text

A particle attaches to the insert with no space. Which form depends on what you know about the insert:

- **You know what it renders** (a concept link, a `$key$` or a `Get…Type('x')` call listed under REFERENCED KEYS, your own display text): write the one correct particle for its last syllable. `[concept_legitimacy]이` (정통성이), `[concept_authority]를` (권위를), `[concept_treasury]로` (국고로).
- **You can't know** (a country, state, character, company, culture or party name from script; a number; a `$key$` not in the glossary): write both forms the way the base game does, consonant form in parentheses: `(은)는`, `(이)가`, `(을)를`, `(와)과`, `(으)로`, `(이)나`, `(이)라는`. So `[ROOT.GetCountry.GetName](은)는`, `[SCOPE.sState('x').GetName](을)를`. Never the other order (`은(는)`, `을(를)`).
- **In a template line** (`# TEMPLATE`), a token the comment names changes from copy to copy, so always give it both forms, even when the glossary shows what this copy renders: `$dixie$(은)는`.
- 의, 에, 에서, 에게, 도, 만, 까지, 부터 never change; prefer them where they read as well.
- `[X.GetAdjective]` renders the country's short name (프랑스, 영국). Put it before a noun: `[X.GetAdjective] 정부`, `[X.GetAdjective] 국민`.
- Pronoun calls (`[CHARACTER.GetHeShe]`, `[CHARACTER.GetHerHis]`, `[CHARACTER.GetHimHer]`) render 그/그녀 and their forms. The checker counts every call, so keep each one where the pronoun goes.
- A `$key$` that inserts a name (a country tag such as `$CZH$`, a culture, a technology) gives the bare name. Where a classifier makes the sentence clearer, add it: `$mass_media$ 기술의 연구가 완료되었습니다`.
- A party's name (`$party_*$`, `sParty(…).GetName`) already ends in 당: never add 당 after it.

Never `GetAltName`; the checker rejects it.

## Numbers

Numbers, percentages and dates come from markup. Never write a number the English doesn't have.

- Put the counter or unit straight after an inserted number: `$N$년`, `$N$개월`, `$N$일`, `$N$개`, `$N$명`, `$N$포인트`.
- Where the English writes a number in the prose, keep it as written (2.5, 1,000). Percentages stay closed up: 10%.
- Use 만 and 억 only where the English spells out a large number in words (million → 100만, billion → 10억); a number from markup stays as the game prints it.

## Punctuation and spacing

- Use half-width punctuation: . , : ; ! ? ( ) and an ellipsis of three points `...`. No full-width marks, no 。 or 「」.
- Space words by standard Korean spacing (띄어쓰기). A link, call or reference is a word like any other: a space before it, and its particle closed up after it.
- A list label ending in a colon stays so, with a space after it: `지도자: [X.GetName]`.
- Write in Hangul only, never Chinese characters. Latin text that stays Latin (GDP, an acronym, a brand) is fine.

## Terminology

The chunk header lists up to three glossaries. Follow them exactly, spacing included:

- **REFERENCED KEYS** show what a link or `$reference$` in this chunk inserts. Use them to pick the particle and make the sentence read right around the insert.
- **MOD TERMS** are the mod's own names, already translated. Use the Korean given.
- **VANILLA TERMS** are the official Korean game terms. Where the English refers to that game thing, use the official Korean, not your own synonym.

These base-game terms recur everywhere. Use them wherever the English means that game thing, linked or not (from the base game's Korean loc):

| English | Korean |
|---|---|
| pop / pops | 인구층 (a mass of people in prose: 인구, 사람들) |
| interest group / political movement | 이해 집단 / 정치 운동 |
| journal entry | 일지 항목 |
| diplomatic play / diplomatic pact | 외교전 / 외교 조약 |
| power bloc / power bloc leader / principle / cohesion | 세력 블록 / 세력 블록 대표국 / 원칙 / 결속력 |
| great / major / minor / insignificant / unrecognized power | 열강 / 강대국 / 개발도상국 / 후진국 / 미승인국 |
| subject / overlord / liberty desire | 종속국 / 지배국 / 독립 열망 |
| vassal / puppet / dominion / protectorate / tributary | 속국 / 괴뢰국 / 자치령 / 피보호국 / 조공국 |
| state (map region) / capital state / strategic region | 주 / 수도 주 / 전략 지역 |
| the state (government, public power) | 국가 (never 주) |
| incorporated / unincorporated state | 편입 주 / 비편입 주 |
| authority / influence / bureaucracy | 권위 / 영향력 / 행정력 |
| legitimacy / approval (of an interest group) / clout | 정통성 / 찬성 / 정치력 |
| radicals / loyalists / turmoil | 급진파 / 충성파 / 갈등 |
| standard of living / literacy / wealth | 생활 수준 / 식자율 / 재산 |
| infamy / prestige / rank | 악명 / 위신 / 순위 |
| leverage | 위상 |
| treaty / article / obligation | 조약 / 조항 / 특약 |
| war / war goal / war support / truce | 전쟁 / 전쟁 목표 / 전쟁 지지 / 휴전 |
| conscription / army / navy / general / admiral | 징병 / 육군 / 해군 / 장군 / 제독 |
| building / production method / construction | 건물 / 생산 방식 / 건설 |
| goods / market / world market / trade | 상품 / 시장 / 세계 시장 / 무역 |
| treasury / gold reserves / money / GDP | 국고 / 금 보유고 / 자금 / GDP |
| investment pool / subsidies | 투자 원천금 / 보조금 |
| tax / tariff / minting / wages | 세금 / 관세 / 조폐 / 임금 |
| loan / debt / credit limit / principal | 대출 / 부채 / 신용 상한 / 대출 원금 |
| law / institution / decree / amendment (to a law) | 법 / 기관 / 칙령 / 증보 |
| technology / innovation / era | 기술 / 혁신 / 시대 |
| homeland | 본토 |
| strata (lower, middle, upper) | 하위 계층 / 중위 계층 / 상위 계층 |
| character / ruler / heir / commander / head of state | 인물 / 통치자 / 후계자 / 지휘관 / 국가 원수 |
| company / company charter / monopoly | 기업 / 기업 정관 / 독점 |
| throughput / productivity / prosperity | 처리율 / 생산성 / 번영 |
| infrastructure / market access | 기반 시설 / 시장 접근성 |
| country / culture / religion / acceptance | 국가 / 문화 / 종교 / 수용도 |
| heritage trait / language trait | 명맥 특성 / 언어 특성 |
| assimilation / conversion / discrimination | 융화 / 개종 / 차별 |
| party / election / ideology | 정당 / 선거 / 이념 |
| civil war / revolution / secession | 내전 / 혁명 / 분리 독립 |
| colony / colonization | 식민지 / 식민화 |
| devastation / migration / mass migration | 황폐화 / 이주 / 집단 이주 |
| dependents / workforce | 피부양 인구 / 노동 종사자 |
| modifier / a bonus or penalty to X | 변화 요인 / X에 대한 보너스 또는 불이익 |
| Landowners / Intelligentsia / Petite Bourgeoisie / Trade Unions | 지주 / 지식인 / 소시민 / 노동조합 |
| Industrialists / Armed Forces / Rural Folk / Devout | 기업가 / 군부 / 전원 주민 / 종교인 |
| Aristocrats / Professionals / Bureaucrats / Capitalists / Clergymen / Clerks | 귀족 / 전문직 / 관료 / 자본가 / 성직자 / 직원 |
| Engineers / Farmers / Laborers / Machinists / Officers / Peasants | 공학자 / 농부 / 노무자 / 기계공 / 장교 / 소작농 |
| Shopkeepers / Slaves / Servicemen (soldiers) | 자영업자 / 노예 / 군인 |
| United Nations / UN | 국제 연합 / 유엔 |

These mod words recur across systems and are settled:

| English | Korean |
|---|---|
| the player | 플레이어 |
| Private Actors (the system and its screen) / an actor | 민간 행위자 / 행위자 |
| a firm (a Private Actors firm) | 회사 (the vanilla company it stands on stays 기업) |
| a movement organization / a criminal network / a regional bloc | 조직 / 범죄 조직망 / 지역 블록 |
| a pledge (an actor's promise) | 공약 |
| privileges and liabilities (of an actor) | 특권과 책무 |
| bill | 법안 |
| census | 인구조사 |
| the Strategic Reserve / its hub | 전략 비축 / 허브 |
| the Drugs good (vanilla's opium, renamed) | 약물 |
| launch window | 발사 시간대 |
| receivership / Debt Receivership | 채무 관리 / 채무 관리 체제 |
| a currency's issuer / to adopt a currency | 발행국 / 통화를 도입하다 |
| Grand Monument(s) | 대기념물 |
| a game rule's Early / Late Unlock setting | 조기 해금 / 후기 해금 |
| Space Forces | 우주군 |

For a term in none of the lists, choose Korean that fits the official game's register, and list it in your report.

Names and labels are short noun phrases, as the official translation writes them: 자유 무역, 군수 산업, 일지 항목. Proper names of real organizations follow their established Korean form (세계은행, 안전보장이사회, 세계보건기구). People, places and companies take their established Korean names (에펠탑, 지멘스, 제너럴 모터스); where none exists, write the name in Hangul by the standard loanword rules (외래어 표기법), and a brand normally written in Latin letters may stay Latin. Translate the descriptive part of a compound name ("Getzner Bludenz Textile Works" → 게츠너 블루덴츠 직물 공장). A generic descriptive name is not a proper name and is translated ("Communist Party" → 공산당).

## Voice and style

The base game's Korean mixes registers by kind of text, and so do we:

- **Event descriptions** (`.d`) are narrated in the plain written form (해라체): ~했다, ~이다, ~하고 있다. The player's government speaks as 우리.
- **Event options** (`.a`, `.b` …) are short and decisive, in the plain form or a spoken line: "협상을 받아들인다.", "절대 인정할 수 없다!", "어쩔 수 없지."
- **Flavor text** (`.f`) may be literary. Speech takes the level the speaker would use (습니다, 해요, 하오, 해라).
- **Descriptions** of concepts, laws, technologies, buildings, modifiers and journal entries, and any tooltip in full sentences, use the polite form (합니다체): ~를 증가시킵니다, ~할 수 있습니다.
- **Short tooltips and effect or condition lines** end in a noun or a nominalized verb with no period: "정통성 증가", "[X.GetName](이)가 전쟁 중임", "~할 수 없음".
- A journal entry's narrated reason or status may use the plain form, as the base game's do. Keep one register within a line.
- Where the English addresses the player ("you", "your"), leave the pronoun out or write 우리 or 자국; 당신 only where nothing else reads.
- **Names and labels** stay short noun phrases. A button is a noun of action (제정, 철회, ~ 시작).
- Keep the English meaning, including hedges and conditions (최대, ~ 이하, ~인 경우). Don't add explanations the English doesn't give.
- Avoid translationese: ~에 의해, ~되어지다, ~들 on every plural. Korean needs 들 only where the plural matters.
