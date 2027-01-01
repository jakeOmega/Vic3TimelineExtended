# Little-Known Laws and Acts

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

One-off events drawn from laws, acts and schemes that few people have heard of: a tax on the childless, half of everybody's
property for those a war ruined, a health minister and the clergy, peanuts by the million acres. They exist to be rare. There is
no journal entry, panel or game rule.

## The Limit (`te_annals_*`)

A player sees at most two in a campaign, each once ever. General ones also keep ten years apart. The AI gets none. The idea and
its limits are the owner's (January 1, 2027: "once or twice a campaign").

| Name | What it is |
|---|---|
| `te_annals_count`, `te_annals_wait`, `te_annals_had_<idea>` | Country variables: how many it had, the ten-year timer, and a mark for each idea. Variables, so a revolution's winner keeps them |
| `te_annals_has_room` | A player's country, not a rebel, with fewer than two. For an event tied to a real date |
| `te_annals_ready` | The same, and the ten years are over. For a general one |
| `te_annals_take = { IDEA = x }` | Counts it, starts the timer, sets the mark and logs `TE_ANNALS`. Called as the event is sent |

An event is counted when it is sent, so it has no trigger of its own: one that is false on the day would use up a place without
showing. Follow-ups, such as a harvest two years later, aren't counted and do test that their land is still held.

A start with dated events of its own uses the same four names. The 1946 start does (`te_annals46`,
`companions/late_start_1946/docs/annals_method.md`), so its dated ones and the general ones share the two places.

## The Events

`te_annals_yearly` draws on the yearly pulse among those whose test in `common/scripted_triggers/te_annals_triggers.txt` holds. Each
has a weight against 80 for nothing, which is about its chance in a hundred in a year when it alone fits: small where the
conditions last for decades, so that the two places aren't gone within a few years, and large for a moment that passes. The clergy's event is sent from the monthly pulse instead, since its law
may be before the chamber for only a few months.

| Event | When it can come | After | Weight |
|---|---|---|---|
| `te_annals.1` A Tax on the Childless | A traditional or pro-natalist family law, and a shrinking population or a generation lost in a war less than six years ago | The Soviet Union, from 1941 to its end, and Poland from 1946 | 12 |
| `te_annals.2` Half of Everything | A war ended less than five years ago and two states lie in ruins, in a country where property is private. The 1946 start counts the world war until May 1950 | West Germany, 1952 | 25 |
| `te_annals.3` The Clergy and the Minister | Charity hospitals, and public health insurance being enacted against a clergy that matters | Ireland, 1951 | monthly |
| `te_annals.4` Peanuts by the Million Acres, then `.5` Less Than the Seed (7 in 10) or `.6` Oil for Every Kitchen (3 in 10) | One of the fifteen richest countries, with Mechanized Farming and a thinly farmed hot colony | Britain in Tanganyika, 1947 to 1951 | 6 |
| `te_annals.7` The Drinker's Booklet | Before 1946. Identification Documents, a clergy that matters, and no Muslim state religion | Sweden, 1919 to 1955 | 3 |
| `te_annals.8` The Match Factory | Before 1946. Chemical works, without Worker Protections, before Plastics | Finland's ban of 1872, the treaty of 1906 | 2 |
| `te_annals.9` The Week Without Sunday | Before 1946. Command Economy and Shift Work, in a Christian or atheist country | The Soviet Union, 1929 | 12 |
| `te_annals.10` Everyone Needs a Surname | Before 1946. Central Archives, and a primary culture without hereditary surnames | Japan 1875, Siam 1913, Persia 1925, Turkey 1934 | 3 |
| `te_annals.11` An Island of Droppings | Before 1946. Intensive Agriculture but not Nitrogen Fixation, a port, and a small coastal country where we have an interest, outside Europe, Canada and northern Asia | The American act of 1856 | 2 |
| `te_annals.12` The Village Nobody Owned | 1888 to 1945. Prussia or Germany with North Rhine, Belgium with Wallonia | Neutral Moresnet, 1816 to 1920 | 3 |
| `te_annals.13` A Man With a Red Flag | Before 1946. Railways and the first car works, before Paved Roads | Britain, 1865 to 1896 | 6 |
| `te_annals.14` Everyone to the Right | Paved Roads, car works and a neighbor, in one of eight countries that did drive on the left. Sweden until 1967, the others before 1946 | Sweden, 1967 | 6 |
| `te_annals.15` The Commission's Report | The United Nations exists, in a small country with serfdom or slavery | Liberia, 1930 | 15 |

## Adding One

1. A test `te_annals_can_<idea>` that includes `NOT = { has_variable = te_annals_had_<idea> }`.
2. An entry in the draw: `te_annals_take`, then `trigger_event`, with a weight as above.
3. The event, with no trigger. `test_annals.py` checks that each one sent by a pulse takes its place first, and that its options differ.
4. A dated one of a later start goes in that start's own pulse, tests `te_annals_has_room`, and ignores the timer.
