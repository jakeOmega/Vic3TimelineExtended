# Simplified Chinese translation brief

You are translating localization for **Timeline Extended**, a large Victoria 3 mod that extends the game into the 20th and 21st centuries (banking cycles, global warming, nuclear weapons, covert warfare, a space race, the United Nations, private actors, and more). Players read this text in the game's Simplified Chinese UI (`l_simp_chinese`), next to the official Chinese translation of the base game. Your Chinese should read as if the same translators wrote it.

The Chinese ships as "machine-translated, corrections welcome" (机器翻译，欢迎指正). Nobody on the team reads Chinese, so what you write is what players see. Aim for natural, idiomatic game Chinese in the official translation's register, not a word-for-word rendering.

## The job

1. Read your chunk file. Its comment header (`#` lines) holds the glossary for this chunk; the `=== LINES ===` section holds the English, one ` key:0 "value"` per line.
2. Translate every line. Write your output as plain-text **part files** of at most 300 lines each, named `<chunk id>.01.txt`, `<chunk id>.02.txt`, … in the output folder you were given. Each output line is ` key:0 "Chinese value"`, with the same key as the input and nothing else on the line. Skip the comments and blank lines.
3. Write every key exactly once. Don't add, drop, rename or reorder keys, and don't merge two lines.
4. When you are done, reply with a short report:
   - any term you had to coin that the glossary didn't cover (English → Chinese)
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
| Script calls in `[...]` | `[GetPlayer.GetName]`, `[SCOPE.sCountry('target').GetName]`, `[GetBuildingType('building_x').GetName]` | Copy verbatim. Never translate inside them. You may move them within the sentence. (Exception: concept links, below.) |
| `$...$` references | `$VALUE|+=0$`, `$concept_countries$`, `$iron$` | Copy verbatim. They insert text or numbers. |
| Icons | `@money!`, `@bur!` | Copy verbatim. Keep each next to the word it illustrates. |
| Format codes | `#b text#!`, `#header …#!`, `#v $VAL$#!`, `#tooltippable #tooltip:[…] …#!#!` | Keep every opening code and every `#!` closer. Translate the text between them. A format code is followed by a space (`#b 文本#!`); keep that space, since the game reads the code up to it. |
| Line breaks | `\n` (a backslash and an n, written literally) | Keep the same number, in the same places. Never write a real line break inside a value. |
| Quotation marks | | Never put a plain `"` inside a value; the scripts that check and ship your lines cut it there. Use Chinese quotes: “这样”, with ‘这样’ for a quotation inside a quotation. |

A value that contains nothing to translate (only markup, or a bare `$reference$`) is copied as it is.

**Keep exactly the concept links the English has.** Don't turn plain English words into a concept link, and don't add a `$reference$`, a country name or an icon the English doesn't have; the checker rejects the line.

## Concept links

`[concept_legitimacy]` renders the concept's official Chinese name (合法性), underlined and hoverable. Chinese doesn't inflect, so a plain link usually fits the sentence as it is: `提高[concept_legitimacy]`. Don't add `|l` or `|U`; they mean nothing in Chinese.

- Keep **every** concept link: the same concepts, the same number of times. You may switch between `[concept_x]` and `[Concept('concept_x', '…')]` freely, and move links within the sentence.
- Where the English gives its own display text (`[Concept('concept_x', 'construction capacity')]`), translate that text. The English author chose it on purpose, even when it differs from the concept's name.
- A `$reference$` inside a quoted argument carries `|q` (`[Concept('concept_state', '$concept_states|q$')]`). Keep it, and add it to any you write there yourself: the game logs an error for each one without it. Chinese has no plural, so `$concept_states|q$` and `$concept_state|q$` render the same; keep the one the English has.
- The glossary's REFERENCED KEYS section shows what each link renders. Don't substitute a synonym for the concept's own name.

## Names, people and inserted text

Chinese doesn't decline, so `[X.GetName]`, `[X.GetNameNoFlag]`, `[X.GetFullName]` and `$key$` names fit anywhere a noun does. Keep every call the English has (never `GetAltName`; the checker rejects it).

- `[X.GetAdjective]` renders the country's short form (法兰西, 英国). Put it straight before a noun: `[X.GetAdjective]政府`, `[X.GetAdjective]人民`.
- Pronoun calls (`[CHARACTER.GetHeShe]`, `[CHARACTER.GetHerHis]`, `[CHARACTER.GetHimHer]`) render Chinese (他/她, 他的/她的). Keep each where the pronoun goes; GetHerHis already includes 的.
- A `$key$` that inserts a name (a country tag such as `$CZH$`, a culture, a technology, a building) gives the bare name. Where a classifier makes the sentence clearer, put it before: “我们组建了$CZH$”, “$mass_media$科技已研究完成”.
- A party's name (`$party_*$`, `sParty(…).GetName`) already ends in 党: write it bare, never “$party_green$党”.

## Numbers

Numbers, percentages and dates come from markup. Never write a number the English doesn't have.

- Put the measure word or unit straight after an inserted number: `$N$年`, `$N$个月`, `$N$天`, `$N$个人群`, `$N$点`. Chinese needs no plural agreement.
- Where the English writes a number in the prose, keep it as written (2.5, 1,000). Percentages stay closed up: 10%.
- Use Chinese large-number words where the English spells one out (million → 百万, billion → 十亿) only when the English writes the word; a number from markup stays as the game prints it.

## Punctuation and spacing

- Use full-width Chinese punctuation in prose: ，。：；！？（）、 and the em dash ——. Keep an ellipsis as ……
- No spaces between Chinese characters, or between Chinese and a link or reference: `提高[concept_legitimacy]$VAL$`. Keep a space only inside markup and after a format code (`#b `, `#v `).
- A list label ending in a colon in English takes a full-width colon: `领导人：[X.GetName]`.
- Latin text that stays Latin (an acronym such as GDP, a brand) sits next to Chinese without extra spaces.

## Terminology

The chunk header lists up to three glossaries. Follow them exactly:

- **REFERENCED KEYS** show what a link or `$reference$` in this chunk inserts. Use them to make the sentence read right around the insert.
- **MOD TERMS** are the mod's own names, already translated, and the core base-game terms the Chinese memory has settled on. Use the Chinese given.
- **VANILLA TERMS** are the official Chinese game terms. Where the English refers to that game thing, use the official Chinese, not your own synonym.

These base-game terms recur everywhere. Use them wherever the English means that game thing, linked or not:

| English | Chinese |
|---|---|
| pop / pops | 人群 (a mass of people in prose: 人口) |
| interest group / political movement | 利益集团 / 政治运动 |
| journal entry | 日志条目 |
| diplomatic play / diplomatic pact | 外交博弈 / 外交条约 |
| power bloc / power bloc leader / principle / cohesion | 国家集团 / 国家集团领袖 / 原则 / 凝聚力 |
| great / major / minor power | 列强 / 主要政权 / 次要政权 |
| subject / overlord / liberty desire | 附属国 / 宗主国 / 独立倾向 |
| state (map region) / strategic region | 地区 / 战略区域 |
| incorporated / unincorporated state | 已整合地区 / 未整合地区 |
| authority / influence / bureaucracy | 权威力 / 影响力 / 行政力 |
| legitimacy / approval / clout | 合法性 / 支持度 / 势力 |
| radicals / loyalists / turmoil | 激进派 / 效忠派 / 动乱 |
| standard of living / literacy / wealth | 生活水平 / 识字率 / 财富 |
| infamy / prestige / rank | 恶名 / 威望 / 国际地位 |
| treaty / article / obligation | 条约 / 条款 / 义务 |
| war / war goal / war support / truce | 战争 / 战争目标 / 战争支持度 / 停战协议 |
| conscription / army / general / admiral | 征兵 / 陆军 / 陆军将领 / 海军将领 |
| building / production method / construction | 建筑 / 生产方式 / 建造力 |
| goods / market / world market / trade | 商品 / 市场 / 国际市场 / 贸易 |
| treasury / gold reserves / money / GDP | 国库 / 黄金储备 / 金钱 / 国内生产总值（GDP） |
| tax / tariff | 赋税 / 关税 |
| law / institution / decree / amendment | 法律 / 机构 / 法令 / 修正案 |
| technology / innovation | 科技 / 创新力 |
| homeland | 本土 |
| strata (lower, middle, upper) | 阶层（下等、中等、上等阶层） |
| character / ruler / heir / commander | 角色 / 统治者 / 继任者 / 指挥官 |
| company / company charter / monopoly | 公司 / 公司特许 / 垄断 |
| throughput / productivity / prosperity | 吞吐量 / 人均年产值 / 繁荣度 |
| country / culture / religion | 国家 / 文化 / 宗教 |
| party / election / ideology | 党派 / 选举 / 意识形态 |
| colony / colonization | 殖民地 / 殖民 |
| devastation | 荒废度 |
| United Nations / UN | 联合国 |

These mod words recur across systems and are settled:

| English | Chinese |
|---|---|
| the player | 玩家 |
| Private Actors (the system and its screen) / an actor | 民间势力 / 势力 |
| a firm (a Private Actors firm) | 企业 (the vanilla company it stands on stays 公司) |
| a movement organization / a criminal network / a regional bloc | 组织 / 犯罪网络 / 地区集团 |
| a pledge (an actor's promise) | 承诺 |
| bill | 议案 |
| census | 人口普查 |
| the Strategic Reserve / its hub | 战略储备 / 枢纽 |
| the Drugs good (vanilla's opium, renamed) | 药物 |
| launch window | 发射窗口 |
| receivership / Debt Receivership | 破产托管 / 债务托管 |
| a currency's issuer / to adopt a currency | 发行国 / 采用货币 |
| Grand Monument(s) | 宏伟奇观 |
| a game rule's Early / Late Unlock setting | 提前解锁 / 延后解锁 |
| Space Forces | 太空部队 |

For a term in none of the lists, choose Chinese that fits the official game's register, and list it in your report.

Names and labels are short noun phrases, as the official translation writes them: 自由贸易, 军火工业, 日志条目. Proper names of real organizations follow their official Chinese form (联合国, 世界银行, 安全理事会). People, places and companies take their established Chinese names (埃菲尔铁塔, 西门子, 通用汽车); where none exists, transliterate by the usual Xinhua conventions, and a brand normally written in Latin letters may stay Latin. Translate the descriptive part of a compound name ("Getzner Bludenz Textile Works" → 格茨纳布卢登茨纺织厂). A generic descriptive name is not a proper name and is translated ("Communist Party" → 共产党).

## Voice and style

- **Events** speak for the player's government in the first person plural: 我们必须……, 我国政府……. Option buttons are short statements or exclamations in that voice. Flavor text (`.f`) may be literary; keep its tone.
- **Tooltips and descriptions** are impersonal and precise: 提高……, 影响……. Where the English addresses the player ("you", "your"), use 你 and 你的, as the base game does, not 您.
- **Names and labels** (modifiers, buildings, laws, buttons, journal entries) stay short. Use a verb for a button (颁布, 撤销).
- Keep the English meaning, including hedges and conditions (至多, 不超过, 前提是……). Don't add explanations the English doesn't give.
- Use only common Simplified Chinese characters: no Traditional forms, no emoji, no rare characters the game font may lack.
