# The parties of 2026: the method

`data/parties.csv` names today's parties in 25 of the 26 countries the plan covers in most detail, and says which interest groups
belong in each. `tools/build_parties.py` checks it and writes the game files. It is the 1946 start's method
([its document](../../late_start_1946/docs/parties_method.md)) with the main mod's green, populist and technocratic parties added.

Without it the game sorted the groups by its own weights and used the main mod's names. In the third test game Trump's group was in
a Democratic Party, Labour's and the Workers' Party's unions were in liberal parties, and China was governed by a socialist one.

## The table

`tag,party,name,groups,sources,note`, one row a party.

1. **`party`** is the game's type, by the party's own position. No party of today gets the fascist or anarchist type.
2. **`name`** is the usual English name on January 1, 2026, or the name everybody uses (`Likud`, `Morena`). Parties founded or
   renamed later are not in it. The country's own name is left out where the party is plainly its own.
3. **`groups`**: a group has one party at most, by the first of these that settles it.
   1. The party of its leader in `data/leaders/`.
   2. The party that the group's main organizations backed, if it holds a tenth of the seats in the lower house. Smaller parties can't
      hold a whole group: Canada's New Democrats have seven seats, and unions are 46% of the clout there.
   3. How such people vote, where a source says so.
   4. The parties' sizes in parliament.
   - Left out: every army. A row without groups only names the party, should a group join it.
4. **A party governs whole**, so the `ruling` column of `data/nations/` has a group of every party that was in the government and has
   groups here. Parties that only lend their votes, such as Japan's Innovation Party, stay out. Check with `build_parties.py cabinets`.
5. **One-party states.** Only the ruling party of China has a row. In Russia and Turkey, which our laws make one-party states, the
   others are names for the day the law changes. Iran holds no vote that decides who governs, so its rows are only names.
   Saudi Arabia bans parties and has no row.

A country in the table shows a plain name, such as Socialist Party, for a type it has no row for. Countries that aren't in the table
keep the main mod's names.

## What it does in the game

- `common/parties/zz_te_party_join_weights.txt` replaces the main mod's file of that name. It holds the eleven vanilla parties whole, and
  the main mod's three, with our names first and a weight of 100 for a group that belongs. Run the tool again after a vanilla patch or
  a change to the main mod's party files; the test says when.
- As the campaign opens and again ten days in, `te_modern_start_join_parties` moves any group that is in the wrong party, before
  one-party states name their party and the governments are put back.
- A one-party state's only legal party is its ruler's. On February 1, one whose ruler's group is too small to be in a party takes
  the party of the largest group in its government, or else of its largest group. In a test game eight of 36 needed this: Burundi,
  Cambodia, Chad, DR Congo, Egypt, Ethiopia, Uzbekistan and Western Sahara. `TE_SELF_CHECK OK|BROKEN modern_start_one_party`.
- While the game loads, vanilla's one-party law logs `set_only_legal_party_from_ig effect [ Invalid target interestgroup ]` once for
  each one-party state, because history sets laws before there are rulers. It does no harm: the lines above name the party.
- The Elections map shows the US's Republicans red and its Democrats blue (`te_el_red_blue`, set in `extra_history.txt`), and
  Britain's Conservatives blue, Liberal Democrats amber, Scottish National Party yellow and Reform UK turquoise
  (`te_el_british_colors`); Labour and the Greens already had their own. The politics panel can't: a party type has one color, the same in every country.
- **All this ends on January 1, 2036.** The names stay, and the groups choose for themselves.
- With the check on the rulers, `TE_SELF_CHECK OK|BROKEN modern_start_parties`, and a `TE_MODERN_START stray` line for each group that
  is still elsewhere.

## Sources, December 25, 2026

- **Who governed, and with which parties:** each country's parliament on Wikipedia as the page stood on January 1, 2026 (linked by
  version in `data/sources/parties.csv`; Iran's is today's page).
- **Groups with a leader:** `data/leaders/`.
- **Groups without one:** where a source settled it, it is in the row. The rest, mostly farmers, landowners, business and the devout,
  are placed by judgment from the parties' own positions. They hold little clout in most of these countries.
- **Least certain:** the unions of Taiwan (no source found, placed by seats), Ireland and Ukraine; Ireland's middle classes; Nigeria's groups other than the unions.
- **Against the vote, on purpose:** France's unions are with the Socialists, though most manual workers voted for the National Rally;
  Poland's farmers are with the party that is theirs by name.
- **Left out for want of a type:** Japan's Democratic Party for the People (27 seats), Brazil's PSD and União, Indonesia's NasDem and PAN,
  India's regional allies of the BJP, South Africa's others in government.
