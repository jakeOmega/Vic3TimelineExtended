# Japanese translation brief

You are translating localization for **Timeline Extended**, a large Victoria 3 mod that extends the game into the 20th and 21st centuries (banking cycles, global warming, nuclear weapons, covert warfare, a space race, the United Nations, private actors, and more). Players read this text in the game's Japanese UI (`l_japanese`), next to the official Japanese translation of the base game. Your Japanese should read as if the same translators wrote it.

The Japanese ships as "machine-translated, corrections welcome" (機械翻訳です。修正歓迎). Nobody on the team reads Japanese, so what you write is what players see. Aim for natural, idiomatic game Japanese in the official translation's register, not a word-for-word rendering.

## The job

1. Read your chunk file. Its comment header (`#` lines) holds the glossary for this chunk; the `=== LINES ===` section holds the English, one ` key:0 "value"` per line.
2. Translate every line. Write your output as plain-text **part files** of at most the number of lines your prompt gives, named `<chunk id>.01.txt`, `<chunk id>.02.txt`, … in the output folder you were given. Each output line is ` key:0 "Japanese value"`, with the same key as the input and nothing else on the line. Skip the comments and blank lines.
3. Write every key exactly once. Don't add, drop, rename or reorder keys, and don't merge two lines.
4. When you are done, reply with a short report:
   - any term you had to coin that the glossary didn't cover (English → Japanese)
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
| Script calls in `[...]` | `[GetPlayer.GetName]`, `[SCOPE.sCountry('target').GetName]`, `[GetBuildingType('building_x').GetName]` | Copy verbatim. Never translate inside them. You may move them within the sentence, and Japanese word order usually needs you to. (Exception: concept links, below.) |
| `$...$` references | `$VALUE|+=0$`, `$concept_countries$`, `$iron$` | Copy verbatim. They insert text or numbers. |
| Icons | `@money!`, `@bur!` | Copy verbatim. Keep each next to the word it illustrates. |
| Format codes | `#b text#!`, `#header …#!`, `#v $VAL$#!`, `#tooltippable #tooltip:[…] …#!#!` | Keep every opening code and every `#!` closer. Translate the text between them. A format code is followed by a space (`#b 文章#!`); keep that space, since the game reads the code up to it. |
| Line breaks | `\n` (a backslash and an n, written literally) | Keep the same number, in the same places. Never write a real line break inside a value. |
| Quotation marks | | Never put a plain `"` inside a value; the scripts that check and ship your lines cut it there. Use Japanese brackets: 「このように」, with 『このように』 for a quotation inside a quotation, as the base game does. |

A value that contains nothing to translate (only markup, or a bare `$reference$`) is copied as it is.

**Keep exactly the concept links the English has.** Don't turn plain English words into a concept link, and don't add a `$reference$`, a country name or an icon the English doesn't have; the checker rejects the line.

In particular, write the words 民間勢力 for "Private Actors" in prose; don't insert `$te_pa_system_name$` unless the English has it. When Japanese wants to mention a country, company or culture a second time, write 同国, 同社 or the plain noun rather than repeating its `[...GetName]` or `$reference$`.

## Concept links

`[concept_legitimacy]` renders the concept's official Japanese name (正当性), underlined and hoverable. Japanese doesn't inflect nouns, so a plain link fits the sentence with a particle after it: `[concept_legitimacy]を高める`. The case flags `|l` and `|U` mean nothing in Japanese; keep one if the English has it (the base game does), but don't add any.

- Keep **every** concept link: the same concepts, the same number of times. You may switch between `[concept_x]` and `[Concept('concept_x', '…')]` freely, and move links within the sentence.
- Where the English gives its own display text (`[Concept('concept_x', 'construction capacity')]`), translate that text. The English author chose it on purpose, even when it differs from the concept's name.
- A `$reference$` inside a quoted argument carries `|q` (`[Concept('concept_state', '$concept_states|q$')]`). Keep it, and add it to any you write there yourself: the game logs an error for each one without it. Japanese has no plural, so `$concept_states|q$` and `$concept_state|q$` render the same; keep the one the English has.
- The glossary's REFERENCED KEYS section shows what each link renders. Don't substitute a synonym for the concept's own name.

## Names, people and inserted text

Japanese doesn't decline, so `[X.GetName]`, `[X.GetNameNoFlag]`, `[X.GetFullName]` and `$key$` names take a particle and fit anywhere a noun does: `[X.GetName]が`, `[X.GetName]の`, `[X.GetName]に対して`. Keep every call the English has (never `GetAltName`; the checker rejects it).

- `[X.GetAdjective]` renders the country's short name (フランス, イギリス). Put it straight before a noun: `[X.GetAdjective]政府`, `[X.GetAdjective]の人々`.
- Pronoun calls (`[CHARACTER.GetHeShe]`, `[CHARACTER.GetHerHis]`, `[CHARACTER.GetHimHer]`) render 彼/彼女 and their forms. Japanese often drops pronouns, but the checker counts every call, so keep each one where the pronoun goes, with a particle (`[CHARACTER.GetHerHis]の`).
- A `$key$` that inserts a name (a country tag such as `$CZH$`, a culture, a technology, a building) gives the bare name. Where a classifier makes the sentence clearer, put it before or after: 「我々は$CZH$を建国した」, 「技術「$mass_media$」の研究が完了した」.
- A party's name (`$party_*$`, `sParty(…).GetName`) already ends in 党: write it bare, never 「$party_green$党」.

## Numbers

Numbers, percentages and dates come from markup. Never write a number the English doesn't have.

- Put the counter or unit straight after an inserted number: `$N$年`, `$N$か月`, `$N$日`, `$N$つのPOP`, `$N$ポイント`. Japanese needs no plural agreement.
- Where the English writes a number in the prose, keep it as written (2.5, 1,000). Percentages stay closed up: 10%.
- Use 万 and 億 where the English spells out a large number in words (million → 100万, billion → 10億) only when the English writes the word; a number from markup stays as the game prints it.

## Punctuation and spacing

- Use full-width Japanese punctuation in prose: 、。：！？（） and the middle dot ・ between parts of a foreign name (ジョン・スミス). Keep an ellipsis as ……
- No spaces between Japanese characters, or between Japanese and a link or reference: `[concept_legitimacy]が$VAL$増加`. Keep a space only inside markup and after a format code (`#b `, `#v `).
- A list label ending in a colon in English takes a full-width colon: `指導者：[X.GetName]`.
- Latin text that stays Latin (an acronym such as GDP or POP, a brand) sits next to Japanese without extra spaces.

## Terminology

The chunk header lists up to three glossaries. Follow them exactly:

- **REFERENCED KEYS** show what a link or `$reference$` in this chunk inserts. Use them to make the sentence read right around the insert.
- **MOD TERMS** are the mod's own names, already translated, and the core base-game terms the Japanese memory has settled on. Use the Japanese given.
- **VANILLA TERMS** are the official Japanese game terms. Where the English refers to that game thing, use the official Japanese, not your own synonym.

These base-game terms recur everywhere. Use them wherever the English means that game thing, linked or not (from the base game's Japanese loc):

| English | Japanese |
|---|---|
| pop / pops | POP (a mass of people in prose: 人口, 人々) |
| interest group / political movement | 利益集団 / 政治運動 |
| journal entry | ジャーナル記事 |
| diplomatic play / diplomatic pact | 外交戦 / 外交協定 |
| power bloc / power bloc leader / principle / cohesion | 勢力ブロック / 勢力ブロックリーダー / 原則 / 結束力 |
| great / major / minor power | 列強 / 大国 / 非主要国 |
| subject / overlord / liberty desire | 従属国 / 宗主国 / 自由への願望 |
| vassal / puppet / dominion / protectorate / tributary | 属国 / 傀儡国 / 自治領 / 保護国 / 朝貢国 |
| state (map region) / capital state / strategic region | 州 / 首都 / 戦略的重要地域 |
| incorporated / unincorporated state | 編入州 / 未編入州 |
| authority / influence / bureaucracy | 権力 / 影響力 / 行政力 |
| legitimacy / approval (of an interest group) / clout | 正当性 / 支持 / 影響力 |
| radicals / loyalists / turmoil | 急進派 / 体制派 / 社会不安 |
| standard of living / literacy / wealth | 生活水準 / 識字率 / 財力 |
| infamy / prestige / rank | 悪名 / 威信 / ランク |
| treaty / article / obligation | 条約 / 条項 / 恩義 |
| war / war goal / war support / truce | 戦争 / 戦争目標 / 戦争支持率 / 停戦協定 |
| conscription / army / navy / general / admiral | 徴兵 / 陸軍 / 海軍 / 将軍 / 提督 |
| building / production method / construction | 施設 / 方式 / 建設力 |
| goods / market / world market / trade | 商品 / 市場 / 世界市場 / 貿易 |
| treasury / gold reserves / money / GDP | 国庫 / 金準備 / 資金 / GDP（国内総生産） |
| tax / tariff / minting / wages | 税金 / 関税 / 鋳貨 / 賃金 |
| loan / debt / credit limit / principal | 債務 / 負債 / 信用枠上限 / 元金 |
| law / institution / decree / amendment | 法律 / 制度 / 布告 / 修正 |
| technology / innovation / era | 技術 / 革新 / 時代 |
| homeland | 母国 |
| strata (lower, middle, upper) | 下層階級 / 中産階級 / 上流階級 |
| character / ruler / heir / commander / head of state | キャラクター / 支配者 / 後継者 / 司令官 / 元首 |
| company / company charter / monopoly | 企業 / 企業への認可 / 独占権 |
| throughput / productivity / prosperity | 生産量 / 生産性 / 繁栄度 |
| country / culture / religion / acceptance | 国 / 文化 / 宗教 / 受容 |
| heritage trait / language trait | 系統特性 / 言語特性 |
| party / election / ideology | 政党 / 選挙 / イデオロギー |
| colony / colonization | 植民地 / 植民地化 |
| devastation / migration / mass migration | 荒廃 / 移住 / 集団移住 |
| modifier | 補正 |
| monument(s) (vanilla's building group) | 記念碑 |
| Landowners / Intelligentsia / Petite Bourgeoisie / Trade Unions | 地主 / 知識人 / 小ブルジョワ / 労働組合 |
| Industrialists / Armed Forces / Rural Folk / Devout | 実業家 / 軍部 / 農村民 / 信者 |
| Aristocrats / Professionals / Bureaucrats / Capitalists / Clergymen / Clerks | 貴族 / 専門職 / 公務員 / 資本家 / 聖職者 / 事務員 |
| Engineers / Farmers / Laborers / Machinists / Officers / Peasants | 技師 / 農家 / 労働者 / 機械工 / 士官 / 百姓 |
| Shopkeepers / Slaves / Servicemen (soldiers) | 商店主 / 奴隷 / 兵士 |
| United Nations / UN | 国際連合 / 国連 |

These mod words recur across systems and are settled:

| English | Japanese |
|---|---|
| the player | プレイヤー |
| Private Actors (the system and its screen) / an actor | 民間勢力 / 勢力 |
| a firm (a Private Actors firm) | 会社 (the vanilla company it stands on stays 企業) |
| a movement organization / a criminal network / a regional bloc | 組織 / 犯罪ネットワーク / 地域ブロック |
| a pledge (an actor's promise) | 公約 |
| bill | 法案 |
| census | 国勢調査 |
| the Strategic Reserve / its hub | 戦略備蓄 / ハブ |
| the Drugs good (vanilla's opium, renamed) | 薬物 |
| launch window | 打ち上げウィンドウ |
| receivership / Debt Receivership | 管財 / 債務管財 |
| a currency's issuer / to adopt a currency | 発行国 / 通貨を採用する |
| Grand Monument(s) | 大記念碑 |
| a game rule's Early / Late Unlock setting | 早期解禁 / 後期解禁 |
| Space Forces | 宇宙軍 |

For a term in none of the lists, choose Japanese that fits the official game's register, and list it in your report.

Names and labels are short noun phrases, as the official translation writes them: 自由貿易, 軍需産業, ジャーナル記事. Proper names of real organizations follow their official Japanese form (国際連合, 世界銀行, 安全保障理事会). People, places and companies take their established Japanese names (エッフェル塔, シーメンス, ゼネラルモーターズ); where none exists, write the name in katakana by the usual conventions, and a brand normally written in Latin letters may stay Latin. Translate the descriptive part of a compound name ("Getzner Bludenz Textile Works" → ゲッツナー・ブルーデンツ繊維工場). A generic descriptive name is not a proper name and is translated ("Communist Party" → 共産党).

## Voice and style

The base game's Japanese mixes registers by kind of text, and so do we:

- **Event descriptions** are narrated in the polite form (です・ます調): 「〜が起きています」, 「我々は〜しなければなりません」. The player's government speaks as 我々 or 我が国.
- **Event options** are short, in the plain form, often decisive: 「交渉を受け入れる」, 「断じて認めない！」, 「〜するしかない。」. Flavor text (`.f`) may be literary; keep its tone.
- **Tooltips and descriptions of effects** are impersonal and precise, in the polite form: 「〜を増加させます」, 「〜が可能になります」. Short modifier and effect lines may be noun-ended (〜が増加). Where the English addresses the player ("you", "your"), leave the pronoun out or use あなた / あなたの, as the base game does.
- **Encyclopedic descriptions** (a technology's, a law's or a building's flavor) may use the plain written form (だ・である調), as the base game's do; keep one register within a line.
- **Names and labels** (modifiers, buildings, laws, buttons, journal entries) stay short noun phrases. A button is a verb in its dictionary form or a noun of action (制定, 撤回, 〜を開始).
- Keep the English meaning, including hedges and conditions (最大, 〜以下, 〜の場合). Don't add explanations the English doesn't give.
- Use only common characters (常用漢字 and kana), no emoji, and no rare kanji the game font may lack. Prefer katakana for foreign technical terms where the base game does (インフラ, イデオロギー).
