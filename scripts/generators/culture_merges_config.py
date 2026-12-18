"""The roster of culture merges: which cultures merge into which, and how closely.

A merge turns a set of closely related cultures (North and South German) into
one national culture (docs/superpowers/archive/specs/2026-11-07-culture-merges-design.md).
This module is the single source the generator and the dispatch script read.

Conventions
-----------
* A **part** is a slot of one or more alternative culture ids. Usually one id.
  Anglophone's second core slot holds ``("yankee", "cm_american")``: Yankee until
  the American merge finishes, its result afterwards.
* **A merged part is represented by its result** (spec section 3). Two merges that
  share a slot culture are a lower and a higher one, and the lower one's result is
  a slot culture of the higher one, so that once the lower merge has switched the
  shared parts the higher one still takes them. A shared core part takes that result
  as an alternative in its own slot (Anglophone's Yankee); an optional one is covered
  once the result is anywhere in the merge (Latin's Platinean slot takes
  ``cm_platine``, which stands for Argentine and Uruguayan too, since one culture
  fills one slot). ``test_culture_merges_config`` lists every shared pair.
* **Core** parts define the merge; **optional** parts join where the starter
  holds most of them. Core parts are ordered **largest first** (1836 pops), since
  the first core part supplies a new culture's heritage, language, religion and
  graphics. Where pops don't decide (Latin), the order is the owner's.
* **Absorb** merges (``new is None``) fold the parts into an existing culture,
  and that result is their first core part: it is held and acceptance-tested
  only, never joined, converted or switched.
* A **new** result is ``cm_<merge key>``. The ``cm_`` prefix keeps clear of other
  mods that define ``german``, since a duplicate culture key is dropped.
* ``components`` names the tier-1 merges a tier-3 merge waits on: the merges
  whose results are among its core parts (Latin: French, Italian).
* A part's ``wait_for`` names vanilla journal entries that work on its culture (a renaissance, the
  Civil War entries, German unification). The merge neither starts on a core part, nor joins a part,
  while **any** country has one of them active (R37: a switch turns the part's pops into the result
  in every country, and the entry reads their fervor or share there), until it has waited
  ``te_cm_wait_cap_years`` (20) years. Two core parts that wait on the same entry share one start
  condition and one status row.
* A merge's ``gate`` is its own historical precondition (owner, 2026-11-09): Germany formed, slavery settled, Public
  Schools or literacy. No gate reads whether the country is a subject (owner, 2026-12-04). A milestone gate opens the start for good once met; a standing one also pauses a running
  merge while it fails. An optional part can carry a standing gate of its own (Afro-American and Afro-Brazilian pops
  join only once slavery is banned). See ``Gate``.
* **Tiers** are numbers: 1 = same language and heritage, 2 = same language
  across heritages (the spec's "1b"), 3 = same language family only (the spec's
  "tier 2"), 4 = the same heritage group with no shared language family, opened by
  Universal Translation (docs/superpowers/specs/2026-12-14-culture-merges-cross-family-design.md).
  A part's tier is **derived** from vanilla's traits (``derive_tier``)
  unless the roster sets it by hand where history disagrees with the traits.
* **Peers** (cross-family spec section 8): two merges that share a culture are a lower
  and a higher one, or declared peers on both sides (``Merge.peers``): then the first
  merge to join the shared culture keeps it, and neither's result stands in for it.
* **Threshold** merges (cross-family spec section 7, ``Merge.threshold``) have no core: every roster culture is an
  optional part, one culture to a part, with a lower merge's result as a part of its own (Latin American lists
  ``cm_platine`` beside Platinean, Argentine and Uruguayan). The merge starts once the cultures that qualify hold half
  the roster's homeland population and every pillar (a language, heritage or language family) is met; the cultures
  that qualify then are its founders, and it is complete once they have all switched. ``Threshold.lead`` supplies what
  one culture must (religion, graphics, name format), and every part of a threshold merge has the merge's tier.

Hand-set tiers (spec section 3: vanilla's traits sometimes disagree with history):
* tier 1: Occitan, Walloon (heritage Netherlandish, not Gallic), French (which
  Walloon's heritage would otherwise put at tier 2), Han with Yue, Hakka and Min
  (four vanilla languages, one Han identity), Japanese with Ryukyuan, Kannada
  (heritage Deccani, not Carnatic), Mazanderani (Tabari, its own language), and
  Mongol with Buryat (its own language in vanilla, often counted a dialect of
  Mongolian);
* tier 3: Catalan, which shares Occitan's language but stays a later join;
* tier 4: Boer in South African (European heritage group, its homeland African).
"""

from __future__ import annotations

from dataclasses import dataclass

TRAITS_KEY = "__traits__"
_MAX_RESULT_CHAIN = 8


@dataclass(frozen=True)
class Gate:
    """A merge's own historical precondition (owner, 2026-11-09): what had to be settled before these peoples could
    become one, beyond the gates every merge has. A formation (Germany), a law (slavery), schooling.

    ``trigger`` is a hand-written country-scope scripted trigger in
    ``common/scripted_triggers/te_culture_merge_gate_triggers.txt``, read on the candidate or the starter.
    A **milestone** stays met once met: it is a start condition only, latched in ``te_cm_gate_met_<m>`` at each
    census, so a later formation (Germany into United Europe) or a civil war's winner keeps it. A **standing**
    condition is also read while the merge runs: while it fails, no culture joins and none converts, complete or not.
    ``clause`` is player text, lowercase and with no full stop, read after "only once" ("we have formed $GER$");
    ``why`` is the status sentence for an idle merge it holds back. Both splice names, never spell them.
    """

    trigger: str
    milestone: bool
    clause: str
    why: str


@dataclass(frozen=True)
class Part:
    """One slot of a merge. ``cultures`` are alternatives filling it, usually one id.

    ``gate``, on an optional part only and only a standing one: a condition of its own for joining and converting,
    read on the starter (Afro-American pops join only once slavery is banned)."""

    cultures: tuple[str, ...]
    tier: int | None = None
    wait_for: tuple[str, ...] = ()
    gate: Gate | None = None


@dataclass(frozen=True)
class NewCulture:
    name: str
    color: tuple[int, int, int]


@dataclass(frozen=True)
class Threshold:
    """A threshold merge's shape (cross-family spec section 7): no core, a population threshold and pillars.

    ``lead`` is the roster culture that supplies what one culture must: religion, graphics, name format, seal and
    assimilation rate (and the minted heritage's group). ``pillars`` are trait keys, each a language
    (``language_hispanophone``), a heritage (``heritage_congolese``) or a language family (``language_group_romance``):
    a part belongs to the pillars its traits name (a result part counts as its first culture's traits). Every pillar
    must be met to start: its qualifying cultures hold a quarter of its homeland population. ``tier`` is every part's,
    unless the roster sets a part's by hand.

    A **capstone** (cross-family spec section 8) has two peer merges as its pillars, each written ``merge:<key>``: a
    part belongs to it when it is in that merge's roster or is its result. ``pillar_share`` names the script value a
    pillar's qualifying cultures must hold: the quarter every threshold merge asks, or the capstone's half."""

    lead: str
    pillars: tuple[str, ...]
    tier: int
    pillar_share: str = "te_cm_th_pillar_share"


@dataclass(frozen=True)
class Merge:
    key: str
    result: str
    new: NewCulture | None
    core: tuple[Part, ...]
    optional: tuple[Part, ...] = ()
    components: tuple[str, ...] = ()
    skip_if_dlc: str | None = None
    gate: Gate | None = None
    # Paused, with the rest of the system, by the Cross-Family Culture Merges rule as well (cross-family spec section 6):
    # true exactly for a merge that starts at tier 4. ``validate`` holds the two together.
    cross_family: bool = False
    # Merges this one shares a culture with where neither is above the other (cross-family spec section 8): the first to
    # join the shared culture keeps it, and neither's result stands in for it in the other. Declared on both sides.
    peers: tuple[str, ...] = ()
    # A threshold merge (cross-family spec section 7): no core, a roster of optional parts, a population threshold and
    # pillars. None for a merge with a core.
    threshold: Threshold | None = None
    # The tier whose technology and years every part takes where its own tier is higher (cross-family spec section 9.5:
    # the indigenous merges take tier 4's rules with tier 2's technology, Mass Media, and its 30 years). Acceptance and
    # the Cross-Family Culture Merges rule stay the part's own tier's. None for every other merge.
    tech_tier: int | None = None


def first_culture(merge: "Merge") -> str:
    """The culture a merge's result takes its traits from: its first core part, or a threshold merge's lead."""
    return merge.threshold.lead if merge.threshold is not None else merge.core[0].cultures[0]


def _p(*cultures: str, tier: int | None = None, wait_for: tuple[str, ...] = (), gate: Gate | None = None) -> Part:
    return Part(tuple(cultures), tier, tuple(wait_for), gate)


def _new(name: str, r: int, g: int, b: int) -> NewCulture:
    return NewCulture(name, (r, g, b))


# Cultures the monthly fervor copy leaves out (owner, 2026-11-07, R41: a switched culture's fervor follows the
# culture it switched into, so vanilla's reads of it read the merged culture's). Ukrainian and Byelorussian merge
# with Russian into East Slavic, and vanilla reads their fervor only for a separate identity: their Cultural
# Renaissances open on it (Ukrainian at 15, Byelorussian at 20; 08_cultural_renaissances.txt) and the Russian Civil
# War releases a homeland culture's states on it (10; 05_russian_civil_war_triggers.txt). Copied, East Slavic's
# fervor would reopen a renaissance for a culture with no people, so theirs drifts to 0 and that content stays shut.
NO_FERVOR_COPY: tuple[str, ...] = ("ukrainian", "byelorussian")


# Traditions a merged culture takes from its parts (owner, 2026-11-09: once a switched part is no longer a primary
# culture, "give the result the component culture's traditions where it makes sense"). A primary culture's traits
# count for acceptance whether or not it has people, so removing Russian from an East Slavic Russia would end the
# acceptance its Russosphere tradition gave Tatars and Bashkirs. The rule: a **core** part's traditions pass to the
# result when the part switches, an optional part's do not (Alemannic's Helvetic tradition says nothing about
# Germans), and these core parts are left out by hand.
TRADITIONS_NOT_CARRIED: dict[tuple[str, str], str] = {
    ("japanese", "ryukyuan"): "the Sinosphere tradition of one prefecture would raise Japan's acceptance of every "
                              "Sinosphere culture",
}


def carries_traditions(merge: "Merge", culture: str) -> bool:
    """Does ``culture``, switching into ``merge``'s result, pass its traditions on?"""
    if (merge.key, culture) in TRADITIONS_NOT_CARRIED:
        return False
    return any(culture in part.cultures for part in merge.core)


# The bespoke gates (owner, 2026-11-09): what history says had to be settled before a set of peoples became one. Each
# trigger is hand-written in common/scripted_triggers/te_culture_merge_gate_triggers.txt, with its reasoning there. A
# formation gate names every tag that stands for the union, vanilla's and the mod's. The texts are player-facing:
# names are spliced ($GER$, $law_slavery_banned$), never spelled, and they hold no digit.
def _formed(name: str, tags: str, why: str) -> Gate:
    return Gate("te_cm_gate_formed_%s" % name, True, "we have formed %s" % tags,
                "%s The merge begins once we have formed %s." % (why, tags))


GATE_FORMED_GERMANY = _formed(
    "germany", "$GER$ or $HRE$",
    "Princes and confessions kept the north and the south apart, and a nation-state of their own is what joined them.")
GATE_FORMED_ITALY = _formed(
    "italy", "$ITA$",
    "Unification came first and the nation after it: once the country was made, its people still had to be made one.")
GATE_FORMED_SCANDINAVIA = _formed(
    "scandinavia", "$SCA$",
    "The northern kingdoms shared a heritage but never a state, and their union movement faded once each went its own way.")
GATE_FORMED_YUGOSLAVIA = _formed(
    "yugoslavia", "$YUG$",
    "Three faiths and two empires divided the South Slavs, and only a kingdom of their own set out to make one nation of them.")
GATE_FORMED_CZECHOSLOVAKIA = _formed(
    "czechoslovakia", "$CZH$",
    "One people was ruled from Vienna and the other from Budapest. A single nation was the doctrine of the republic they "
    "founded together.")
GATE_FORMED_LA_PLATA = _formed(
    "la_plata", "$PLT$",
    "The provinces of the River Plate broke apart into rival republics, and only their union can undo what separate "
    "statehood made.")
GATE_FORMED_GRAN_COLOMBIA = _formed(
    "gran_colombia", "$GCO$",
    "Bolívar's republic broke into three, each building an identity of its own, and only their union can undo it.")
GATE_FORMED_ANDES = _formed(
    "andes", "$PBC$ or $FND$",
    "Peru and Bolivia were one confederation until war split them, and only a union can undo what separate statehood made.")
GATE_FORMED_DRAVIDA_NADU = _formed(
    "dravida_nadu", "$DRA$",
    "Four literary languages divide the south, and each won a state of its own. Only the movement for a southern nation "
    "ever claimed them as one people.")
# The mod's Nusantara (NUS) counts too, and is called Indonesia in game as well, so the text names one.
GATE_FORMED_INDONESIA = _formed(
    "indonesia", "$IDN$",
    "A common national language came with the independence movement and the republic it founded.")
GATE_MEIJI = Gate(
    "te_cm_gate_meiji", True,
    "the restoration crisis is over: $je_meiji_restoration$ has concluded, or the $law_bakufu$ law is gone",
    "The shogunate kept Ryukyu nominally foreign to protect its trade with China. The modern state that followed annexed "
    "it and schooled its people in the standard language. The merge begins once $je_meiji_restoration$ has concluded, or "
    "the $law_bakufu$ law is gone.")
GATE_SLAVERY_SETTLED = Gate(
    "te_cm_gate_slavery_settled", False,
    "slavery is settled one way or the other, and any civil war over it has ended: the $law_slavery_banned$ law with "
    "$je_acw_countdown$ over, or slavery legal in every state under $law_slave_trade$ or $law_debt_slavery$",
    "A house divided against itself cannot stand. While slavery is legal in some states and not in others, these "
    "peoples stay apart. The merge begins once slavery is banned and $je_acw_countdown$ is over, or once it is legal in "
    "every state under $law_slave_trade$ or $law_debt_slavery$, and any civil war over it has ended.")
GATE_SLAVERY_BANNED = Gate(
    "te_cm_gate_slavery_banned", False,
    "the $law_slavery_banned$ law is in force",
    "No common identity was ever on offer between a free country and a slaveholding one. The merge begins once the "
    "$law_slavery_banned$ law is in force.")
# The schooling gate's literacy bar, te_cm_gate_literacy, spliced as a script value (every figure is one, never a
# digit).
_LITERACY_BAR = "[GetPlayer.MakeScope.ScriptValue('te_cm_gate_literacy')|%0]"
GATE_SCHOOLING = Gate(
    "te_cm_gate_schooling", False,
    "the $law_public_schools$ law is in force, or our literacy is at least %s" % _LITERACY_BAR,
    "Spoken languages this far apart gave way to one only once schools taught the national standard in every village, "
    "whoever ran them. The merge begins once the $law_public_schools$ law is in force or our literacy is at least %s."
    % _LITERACY_BAR)
# Arab and East African read the schooling gate with a reason of their own. Until 2026-12-04 both also needed the
# starter to be no subject, and Hindustani and Filipino needed that alone; the owner: "I don't think cultural merges
# should gate on being a subject/independent". A subject's sphere is itself and its own subjects, so a subject
# starter converts only its own pops and its subjects'.
GATE_SCHOOLING_STANDARD = Gate(
    "te_cm_gate_schooling", False,
    GATE_SCHOOLING.clause,
    "The shared standard language spread through the schools, whoever ran them, and through national broadcasts. The "
    "merge begins once the $law_public_schools$ law is in force or our literacy is at least %s." % _LITERACY_BAR)
# Pan-Asian (cross-family spec section 8): the capstone begins once one of its two peer merges is complete.
GATE_ASIAN_PEER_COMPLETE = Gate(
    "te_cm_gate_asian_peer_complete", True,
    "the $cm_east_asian$ or the $cm_southeast_asian$ merge is complete",
    "A people spanning East and Southeast Asia could form only once one side had become one. The merge begins once the "
    "$cm_east_asian$ or the $cm_southeast_asian$ merge is complete.")


MERGES: tuple[Merge, ...] = (
    Merge(
        "german", "cm_german", _new("German", 118, 120, 128),
        # je_german_unification_idea completes on North German fervor 40 and South German fervor 30. No
        # wait: a switched part's fervor follows the merged culture's (te_cmg_copy_fervor_all; owner,
        # 2026-11-07, in place of R37's wait), so the entry reads German fervor once a part has switched.
        core=(_p("north_german"), _p("south_german")),
        optional=(_p("alemannic"), _p("east_german")),
        gate=GATE_FORMED_GERMANY,
        peers=("swiss",),
    ),
    Merge(
        "italian", "cm_italian", _new("Italian", 40, 140, 90),
        core=(_p("north_italian"), _p("south_italian")),
        optional=(_p("corsican"),),
        gate=GATE_FORMED_ITALY,
    ),
    Merge(
        "scandinavian", "cm_scandinavian", _new("Scandinavian", 66, 130, 190),
        core=(_p("swedish"), _p("danish"), _p("norwegian")),
        optional=(_p("icelandic"),),
        gate=GATE_FORMED_SCANDINAVIA,
    ),
    Merge(
        "east_slavic", "cm_east_slavic", _new("East Slavic", 168, 62, 52),
        core=(
            _p("russian"),
            _p("ukrainian", wait_for=("je_ukraine_cultural_renaissance",)),
            _p("byelorussian", wait_for=("je_belarus_cultural_renaissance",)),
        ),
    ),
    Merge(
        "yugoslav", "cm_yugoslav", _new("Yugoslav", 28, 84, 150),
        # je_the_balkan_league can only be activated while Serb, Bulgarian or Greek fervor is above 75
        # (05_balkan_wars.txt:58-62). No wait: a switched part's fervor follows Yugoslav fervor
        # (te_cmg_copy_fervor_all; owner, 2026-11-07, in place of R37's wait).
        core=(_p("serb"), _p("croat"), _p("bosniak")),
        optional=(_p("slovene"), _p("bulgarian")),
        gate=GATE_FORMED_YUGOSLAVIA,
    ),
    Merge(
        "czechoslovak", "cm_czechoslovak", _new("Czechoslovak", 205, 90, 130),
        core=(_p("czech"), _p("slovak")),
        optional=(_p("sorb"),),
        gate=GATE_FORMED_CZECHOSLOVAKIA,
    ),
    Merge("hungarian", "hungarian", None, core=(_p("hungarian"), _p("szekely"))),
    Merge("dutch", "dutch", None, core=(_p("dutch"), _p("flemish")), peers=("belgian",)),
    Merge("finnish", "finnish", None, core=(_p("finnish"), _p("karelian"))),
    Merge(
        "french", "french", None,
        # Walloon (Netherlandish heritage) and Occitan (its own language) read as
        # French from the Third Republic on; Catalan, mostly in Spain, stays a
        # later, tier-3 join. Walloon is optional (owner, 2026-11-09): its homeland
        # is Belgium's, which France's sphere holds only by annexing Belgium or
        # making it a subject, so as a core culture it held back the whole merge,
        # Occitan included. It still joins at tier 1 once the sphere holds Wallonia.
        core=(_p("french", tier=1), _p("occitan", tier=1)),
        optional=(_p("wallonian", tier=1), _p("catalan", tier=3)),
        gate=GATE_SCHOOLING,
        peers=("belgian",),
    ),
    Merge("british", "british", None, core=(_p("british"), _p("scottish"))),
    Merge(
        "american", "cm_american", _new("American", 70, 60, 150),
        core=(_p("yankee"), _p("dixie", wait_for=("je_acw_reincorporate",))),
        optional=(_p("afro_american", wait_for=("je_acw_equality",), gate=GATE_SLAVERY_BANNED),),
        gate=GATE_SLAVERY_SETTLED,
    ),
    Merge(
        "anglophone", "cm_anglophone", _new("Anglophone", 124, 66, 150),
        core=(_p("british"), _p("yankee", "cm_american")),
        optional=(
            _p("anglo_canadian"),
            _p("australian"),
            _p("scottish"),
            _p("dixie", wait_for=("je_acw_reincorporate",)),
            _p("afro_american", wait_for=("je_acw_equality",)),
        ),
        gate=GATE_SLAVERY_BANNED,
        peers=("canadian",),
    ),
    Merge(
        "brazilian", "brazilian", None,
        core=(
            _p("brazilian"), _p("nordestino"), _p("paulista"), _p("amazonic"),
            _p("sulista", wait_for=("ragamuffin_war",)),
        ),
        optional=(_p("afro_brazilian", gate=GATE_SLAVERY_BANNED),),
        skip_if_dlc="rp1_content",
    ),
    Merge(
        "platine", "cm_platine", _new("Platine", 90, 170, 215),
        core=(_p("platinean"), _p("argentine"), _p("uruguayan"), _p("paraguayan")),
        gate=GATE_FORMED_LA_PLATA,
    ),
    Merge(
        "andean", "cm_andean", _new("Andean", 196, 132, 40),
        core=(_p("north_andean"), _p("south_andean"), _p("peruvian"), _p("bolivian")),
        gate=GATE_FORMED_ANDES,
    ),
    Merge(
        "gran_colombian", "cm_gran_colombian", _new("Gran Colombian", 232, 200, 48),
        core=(_p("colombian"), _p("venezuelan"), _p("ecuadorian")),
        gate=GATE_FORMED_GRAN_COLOMBIA,
    ),
    Merge(
        "chinese", "han", None,
        # Four vanilla languages, one historical Han identity (spec section 3).
        core=(_p("han", tier=1), _p("yue", tier=1), _p("min", tier=1), _p("hakka", tier=1)),
        gate=GATE_SCHOOLING,
    ),
    Merge("japanese", "japanese", None, core=(_p("japanese", tier=1), _p("ryukyuan", tier=1)), gate=GATE_MEIJI),
    Merge(
        "arab", "cm_arab", _new("Arab", 30, 112, 70),
        core=(_p("maghrebi"), _p("misri"), _p("mashriqi"), _p("bedouin"), _p("yemenite")),
        optional=(_p("sudanese"), _p("haratin"), _p("bidan")),
        gate=GATE_SCHOOLING_STANDARD,
    ),
    Merge(
        "persian", "persian", None,
        # Both added by the owner, 2026-11-09. Mazanderani (Tabari, its own language in vanilla) joins at tier 1,
        # like Occitan: Shia and Persianate, its homeland wholly Iran's, and no separatist movement. Baluchi keeps
        # the tier its traits give (3): a Sunni people living mostly outside Persia in 1836, which only a long,
        # accepted hold would fold in.
        core=(_p("persian"), _p("luri")),
        optional=(_p("tajik"), _p("hazara"), _p("mazanderani", tier=1), _p("baluchi")),
    ),
    Merge(
        "oghuz_turkic", "cm_oghuz_turkic", _new("Oghuz Turkic", 222, 44, 70),
        core=(_p("turkish"), _p("azerbaijani")),
        optional=(_p("turkmen"),),
    ),
    Merge(
        "hindustani", "hindustani", None,
        core=(_p("hindustani"), _p("avadhi"), _p("bundeli"), _p("chhattisgarhi"), _p("bageli")),
    ),
    Merge(
        "dravidian", "cm_dravidian", _new("Dravidian", 156, 92, 34),
        # Kannada is Deccani, Tamil and Malayalam Carnatic; Telugu a separate language.
        core=(_p("tamil"), _p("kannada", tier=1), _p("malayalam")),
        optional=(_p("telegu"),),
        gate=GATE_FORMED_DRAVIDA_NADU,
    ),
    Merge(
        "indonesian", "cm_indonesian", _new("Indonesian", 214, 76, 40),
        core=(_p("javan"), _p("malay"), _p("sumatran"), _p("bornean")),
        optional=(_p("balinese"),),
        gate=GATE_FORMED_INDONESIA,
    ),
    Merge(
        "filipino", "filipino", None,
        core=(_p("filipino"), _p("visayan"), _p("tagalog"), _p("ilocano")),
    ),
    Merge(
        "nguni", "cm_nguni", _new("Greater Nguni", 110, 70, 40),
        core=(_p("nguni"), _p("zulu"), _p("xhosa")),
    ),
    Merge(
        "latin", "cm_latin", _new("Latin", 170, 110, 200),
        core=(_p("french"), _p("cm_italian"), _p("spanish"), _p("portuguese")),
        # Latin is Europe's Romance cultures and Romanian: the Americas' go through Latin American (cross-family spec
        # section 9.3, Q8), which took Platinean (with cm_platine), Argentine, Uruguayan and Chilean from here.
        optional=(_p("romanian"),),
        components=("french", "italian"),
    ),
    Merge(
        "pan_slavic", "cm_pan_slavic", _new("Pan-Slavic", 150, 30, 30),
        core=(_p("cm_east_slavic"), _p("cm_czechoslovak"), _p("cm_yugoslav")),
        optional=(_p("polish"), _p("slovene"), _p("bulgarian")),
        components=("east_slavic", "czechoslovak", "yugoslav"),
    ),
    Merge(
        "pan_turkic", "cm_pan_turkic", _new("Pan-Turkic", 40, 170, 190),
        core=(_p("cm_oghuz_turkic"), _p("uzbek"), _p("kazak"), _p("tatar"), _p("kirgiz")),
        optional=(_p("bashkir"), _p("crimean_tatar"), _p("caucasian_turk"), _p("uighur")),
        components=("oghuz_turkic",),
    ),
    Merge(
        "pan_malay", "cm_pan_malay", _new("Pan-Malay", 236, 150, 30),
        core=(_p("cm_indonesian"), _p("filipino")),
        components=("indonesian", "filipino"),
    ),
    Merge(
        "east_african", "cm_east_african", _new("East African", 20, 130, 120),
        # Tier 3 with no tier-1 merge to wait for (owner's ruling).
        core=(_p("swahili"), _p("nyamwezi"), _p("sukuma")),
        optional=(_p("yao"), _p("makua"), _p("lacustrine_bantu"), _p("kikuyu")),
        gate=GATE_SCHOOLING_STANDARD,
    ),
    # New merges go at the end: a merge's 1-based place in this tuple is the index te_cm_in_<c> stores in a save.
    # Two revival merges for challenge runs (cross-family spec section 9.4). Pan-Mongol is the Pan-Mongolist programme of
    # 1911: Buryat's homeland is Russia's, so Mongolia starts it only once its sphere holds Buryatia. Buryat is its own
    # language in vanilla (tier 3 by its traits) and is set to tier 1 by hand, as Mazanderani is, since it is often
    # counted a dialect of Mongolian. Polynesian, Hawaiian and Maori share a language and a heritage.
    Merge(
        "mongol", "mongol", None,
        core=(_p("mongol", tier=1), _p("buryat", tier=1)),
        optional=(_p("kalmyk"),),
    ),
    Merge(
        "polynesian", "polynesian", None,
        core=(_p("polynesian"), _p("hawaiian")),
        optional=(_p("maori"),),
    ),
    # Tier 4, core and optional (cross-family spec section 9.2): merges across language families inside one heritage
    # group, opened by Universal Translation.
    Merge(
        "canadian", "cm_canadian", _new("Canadian", 200, 30, 45),
        core=(_p("anglo_canadian"), _p("franco_canadian")),
        cross_family=True,
        peers=("anglophone",),
    ),
    Merge(
        "belgian", "cm_belgian", _new("Belgian", 230, 190, 20),
        # Flemish is a core culture of Dutch and Wallonian an optional one of French: whichever merge joins it first
        # keeps it (peers), and Dutch then ends with its core gone (te_cmg_dutch_core_left).
        core=(_p("flemish"), _p("wallonian")),
        cross_family=True,
        peers=("dutch", "french"),
    ),
    Merge(
        "swiss", "cm_swiss", _new("Swiss", 230, 70, 90),
        # Both carry vanilla's Helvetic tradition, so the result does (R13).
        core=(_p("alemannic"), _p("francoprovencal")),
        cross_family=True,
        peers=("german",),
    ),
    Merge(
        "south_african", "cm_south_african", _new("South African", 0, 122, 77),
        # Zulu's slot takes the Greater Nguni result, as Anglophone's Yankee slot takes American's; Xhosa and Nguni are
        # optional, since once Greater Nguni has switched them only its result is left. Boer is set to tier 4 by hand
        # (European heritage group): its gate, a Boer-led country fully accepting Black South Africans, is the
        # post-apartheid settlement itself.
        core=(_p("zulu", "cm_nguni"), _p("sotho"), _p("tswana"), _p("boer", tier=4)),
        optional=(_p("xhosa"), _p("nguni"), _p("griqua"), _p("khoisan")),
        cross_family=True,
        peers=("pan_bantu",),
    ),
    # Tier 3 (cross-family spec section 9.3): the Indo-Aryan peoples of India around Hindustani, a new culture rather
    # than Hindustani absorbing the rest (after the Bengali Language Movement and the anti-Hindi agitations, that would
    # read as Hindi imposition). Bengali, Panjabi and Sindhi are optional: partition puts most of their people outside
    # India, so as core cultures they would hold up a post-partition India, as Walloon held up France.
    Merge(
        "indic", "cm_indic", _new("Indic", 250, 120, 0),
        core=(_p("hindustani"), _p("bihari"), _p("marathi"), _p("gujarati"), _p("rajput"), _p("oriya")),
        optional=(
            _p("bengali"), _p("panjabi"), _p("sindi"), _p("assamese"), _p("kashmiri"), _p("kho"), _p("nepali"),
            _p("pahari"), _p("sinhala"), _p("deccani"), _p("pathan"),
        ),
        components=("hindustani",),
    ),
    # Tier 3 threshold merges (cross-family spec sections 7 and 9.3): no core, one part per roster culture, a lower
    # merge's result a part of its own. Latin American is the Latin American settler heritage, 15 Hispanophone and 5
    # Lusophone cultures, with the Platine, Andean and Gran Colombian results and Brazilian (an absorb result, already a
    # roster culture); its pillars are the two languages. Mexican leads: the largest Hispanophone people.
    Merge(
        "latin_american", "cm_latin_american", _new("Latin American", 200, 60, 60),
        core=(),
        optional=(
            _p("mexican"), _p("central_american"), _p("caribeno"), _p("colombian"), _p("venezuelan"), _p("ecuadorian"),
            _p("north_andean"), _p("south_andean"), _p("peruvian"), _p("bolivian"), _p("chilean"), _p("platinean"),
            _p("argentine"), _p("uruguayan"), _p("paraguayan"),
            _p("brazilian"), _p("nordestino"), _p("paulista"), _p("amazonic"), _p("sulista"),
            _p("cm_platine"), _p("cm_andean"), _p("cm_gran_colombian"),
        ),
        threshold=Threshold("mexican", ("language_hispanophone", "language_lusophone"), 3),
    ),
    # Every culture speaking a Bantu language: four Bantu heritages as pillars, and Tiv and Fang (Guinean heritage)
    # besides. The East African and Greater Nguni results are parts of their own. Peer of South African, which shares the
    # Nguni cultures, Sotho and Tswana. Bakongo leads: the old kingdom at the centre of the Bantu world.
    Merge(
        "pan_bantu", "cm_pan_bantu", _new("Pan-Bantu", 135, 85, 10),
        core=(),
        optional=(
            _p("bakongo"), _p("luba"), _p("lunda"), _p("mongo"), _p("equatorial_bantu"), _p("fluvian_bantu"),
            _p("swahili"), _p("nyamwezi"), _p("sukuma"), _p("baganda"), _p("kikuyu"), _p("ruanda"), _p("rundi"),
            _p("lacustrine_bantu"), _p("chewa"), _p("lomwe"), _p("makua"), _p("yao"),
            _p("nguni"), _p("zulu"), _p("xhosa"), _p("sotho"), _p("tswana"), _p("shona"), _p("sena"), _p("tonga"),
            _p("herero"), _p("ovimbundu"), _p("kavango_bantu"),
            _p("tiv"), _p("fang"),
            _p("cm_east_african"), _p("cm_nguni"),
        ),
        threshold=Threshold(
            "bakongo", ("heritage_congolese", "heritage_eastern_bantu", "heritage_southern_bantu", "heritage_southwest_bantu"), 3),
        peers=("south_african", "west_african"),
    ),
    # Tier 4 threshold merges (cross-family spec sections 6, 7 and 9.1): one part per roster culture, a lower merge's
    # result a part of its own, pillars that are language families, and a part outside the lead's heritage group set to
    # tier 4 by hand, each with its reason. Every one makes a language in a family of its own.
    # European: the European heritage group without its settler heritages, Australian (both through Anglophone, a part
    # here and of Pan-American), Boer, and the four Pan-Turkic cultures of European heritage, which go with Middle
    # Eastern. French leads: the founding language of the European institutions. Peer of Middle Eastern (Armenian) and
    # of Pan-American (the Anglophone result).
    Merge(
        "european", "cm_european", _new("European", 30, 60, 170),
        core=(),
        optional=(
            # Romance
            _p("french"), _p("occitan"), _p("francoprovencal"), _p("wallonian"), _p("catalan"), _p("spanish"),
            _p("portuguese"), _p("galician"), _p("aragonese"), _p("asturleonese"), _p("iberian"), _p("north_italian"),
            _p("south_italian"), _p("corsican"), _p("romanian"),
            # Germanic
            _p("north_german"), _p("south_german"), _p("east_german"), _p("alemannic"), _p("dutch"), _p("flemish"),
            _p("british"), _p("scottish"), _p("danish"), _p("swedish"), _p("norwegian"), _p("icelandic"), _p("ashkenazi"),
            # Slavic
            _p("russian"), _p("ukrainian"), _p("byelorussian"), _p("polish"), _p("czech"), _p("slovak"), _p("sorb"),
            _p("serb"), _p("croat"), _p("bosniak"), _p("slovene"), _p("bulgarian"),
            # Uralic, Celtic, Baltic, the Caucasus and the rest
            _p("finnish"), _p("karelian"), _p("estonian"), _p("hungarian"), _p("szekely"), _p("sami"), _p("mari"),
            _p("mordvin"), _p("udmurt"),
            _p("irish"), _p("welsh"), _p("scottish_gaelic"), _p("breton"),
            _p("latvian"), _p("lithuanian"),
            _p("georgian"), _p("armenian"), _p("ossetian"), _p("dagestani"), _p("chechen"), _p("abkhazian"),
            _p("circassian"),
            _p("albanian"), _p("greek"), _p("maltese"), _p("basque"), _p("chuvash"),
            # Lower results
            _p("cm_german"), _p("cm_italian"), _p("cm_latin"), _p("cm_scandinavian"), _p("cm_east_slavic"),
            _p("cm_czechoslovak"), _p("cm_yugoslav"), _p("cm_pan_slavic"), _p("cm_anglophone"), _p("cm_belgian"),
            _p("cm_swiss"),
        ),
        threshold=Threshold("french", ("language_group_romance", "language_group_germanic", "language_group_slavic"), 4),
        cross_family=True,
        peers=("middle_eastern", "pan_american"),
    ),
    # Indian: the South Asian heritage group, with Pathan (Iranian heritage, an Indo-Aryan language, its homeland in
    # India) and the three Tibeto-Burman peoples of India's northeast (Southeast Asian heritage) by hand. Hindustani
    # leads. Peer of Southeast Asian (Manipuri, Lushai, Naga).
    Merge(
        "indian", "cm_indian", _new("Indian", 250, 200, 120),
        core=(),
        optional=(
            _p("hindustani"), _p("avadhi"), _p("bundeli"), _p("chhattisgarhi"), _p("bageli"), _p("bihari"),
            _p("bengali"), _p("oriya"), _p("assamese"), _p("marathi"), _p("deccani"), _p("gujarati"), _p("rajput"),
            _p("panjabi"), _p("sindi"), _p("kashmiri"), _p("kho"), _p("nepali"), _p("pahari"), _p("sinhala"),
            _p("pathan", tier=4),  # Iranian heritage; Hindustani-speaking, its homeland in India
            _p("tamil"), _p("telegu"), _p("kannada"), _p("malayalam"), _p("gondi"),
            # Southeast Asian heritage, homelands in India's northeast
            _p("manipuri", tier=4), _p("lushai", tier=4), _p("naga", tier=4),
            _p("cm_indic"), _p("cm_dravidian"),
        ),
        threshold=Threshold("hindustani", ("language_group_indo_aryan", "language_group_dravidian"), 4),
        cross_family=True,
        peers=("southeast_asian", "pan_asian"),
    ),
    # Middle Eastern: the Middle Eastern and Central Asian heritage groups without Pathan, with Armenian (the
    # Persianate tradition), Sudanese and Haratin (Arabic-speaking, already in the Arab merge) and the four Pan-Turkic
    # cultures of European heritage. The Central Asian peoples are set to tier 4 too: another heritage group, though
    # Turkic and Iranic as two of the pillars. Mashriqi leads: Baghdad's House of Wisdom, the translation movement this
    # merge's technology recalls. Peer of European (Armenian).
    Merge(
        "middle_eastern", "cm_middle_eastern", _new("Middle Eastern", 0, 100, 60),
        core=(),
        optional=(
            # Semitic
            _p("mashriqi"), _p("misri"), _p("maghrebi"), _p("bedouin"), _p("yemenite"), _p("bidan"), _p("assyrian"),
            _p("sudanese", tier=4), _p("haratin", tier=4),  # Afro-Arab heritage, Arabic-speaking, in the Arab merge
            # Iranic
            _p("persian"), _p("luri"), _p("kurdish"), _p("baluchi"), _p("mazanderani"), _p("pashtun"), _p("tajik"),
            _p("hazara", tier=4),  # Central Asian heritage group
            # Turkic
            _p("turkish"), _p("azerbaijani"),
            _p("turkmen", tier=4), _p("uzbek", tier=4), _p("kazak", tier=4), _p("kirgiz", tier=4),
            _p("uighur", tier=4),  # Central Asian heritage group
            # European heritage, in the Pan-Turkic merge
            _p("tatar", tier=4), _p("bashkir", tier=4), _p("crimean_tatar", tier=4), _p("caucasian_turk", tier=4),
            # The rest
            _p("berber"), _p("tuareg"), _p("sephardic"),
            _p("armenian", tier=4),  # European heritage; the Persianate tradition
            # Lower results
            _p("cm_arab"), _p("cm_oghuz_turkic"), _p("cm_pan_turkic"),
        ),
        threshold=Threshold("mashriqi", ("language_group_semitic", "language_group_iranic", "language_group_turkic"), 4),
        cross_family=True,
        peers=("european",),
    ),
    # Ethiopian (the Horn of Africa): the Abyssinian heritage and Somali, Semitic and Kushitic. Amhara leads.
    Merge(
        "ethiopian", "cm_ethiopian", _new("Ethiopian", 80, 30, 90),
        core=(),
        optional=(
            _p("amhara"), _p("tigray"), _p("oromo"), _p("afar"), _p("sidama"), _p("beja"), _p("somali"),
        ),
        threshold=Threshold("amhara", ("language_group_semitic", "language_group_kushitic"), 4),
        cross_family=True,
    ),
    # Pan-American: the Latin American and North American settler heritages, with the five Afro-American cultures
    # (African diaspora heritage) by hand, and the results of the American merges, Anglophone among them. Yankee leads.
    # Peer of European (the Anglophone result, whose homelands span the Atlantic).
    Merge(
        "pan_american", "cm_pan_american", _new("Pan-American", 120, 30, 150),
        core=(),
        optional=(
            # Germanic
            _p("yankee"), _p("dixie"), _p("anglo_canadian"),
            # Romance
            _p("franco_canadian"), _p("cajun"), _p("mexican"), _p("central_american"), _p("caribeno"), _p("colombian"),
            _p("venezuelan"), _p("ecuadorian"), _p("north_andean"), _p("south_andean"), _p("peruvian"), _p("bolivian"),
            _p("chilean"), _p("platinean"), _p("argentine"), _p("uruguayan"), _p("paraguayan"), _p("brazilian"),
            _p("nordestino"), _p("paulista"), _p("amazonic"), _p("sulista"),
            # African diaspora heritage: the Americas are their homeland
            _p("afro_american", tier=4), _p("afro_caribbean", tier=4), _p("afro_caribeno", tier=4),
            _p("afro_brazilian", tier=4), _p("afro_antillean", tier=4),
            # Lower results
            _p("cm_american"), _p("cm_anglophone"), _p("cm_canadian"), _p("cm_platine"), _p("cm_andean"),
            _p("cm_gran_colombian"), _p("cm_latin_american"),
        ),
        threshold=Threshold("yankee", ("language_group_germanic", "language_group_romance"), 4),
        cross_family=True,
        peers=("european",),
    ),
    # East Asian: the Sinitic, Japonic and Koreanic peoples, Miao and Yi, with Vietnamese, Zhuang and Manchu (the
    # Sinosphere tradition) by hand. Tibetan is left out (spec section 10, Q9). Han leads. Peer of Southeast Asian
    # (Vietnamese, Zhuang).
    Merge(
        "east_asian", "cm_east_asian", _new("East Asian", 230, 0, 110),
        core=(),
        optional=(
            _p("han"), _p("yue"), _p("min"), _p("hakka"), _p("japanese"), _p("ryukyuan"), _p("korean"), _p("miao"),
            _p("yi"),
            # The Sinosphere tradition: another heritage group
            _p("vietnamese", tier=4), _p("zhuang", tier=4), _p("manchu", tier=4),
        ),
        threshold=Threshold("han", ("language_group_sinitic", "language_group_japonic", "language_group_koreanic"), 4),
        cross_family=True,
        peers=("southeast_asian",),
    ),
    # Southeast Asian: the Southeast Asian heritage group, Austronesian, Daic and Austroasiatic (and Tibeto-Burman, and
    # the two Hispanophone Filipino cultures). Javan leads: Indonesia, the largest people. Peer of East Asian
    # (Vietnamese, Zhuang) and Indian (Manipuri, Lushai, Naga).
    Merge(
        "southeast_asian", "cm_southeast_asian", _new("Southeast Asian", 30, 150, 150),
        core=(),
        optional=(
            # Austronesian
            _p("javan"), _p("malay"), _p("sumatran"), _p("bornean"), _p("balinese"), _p("batak"), _p("dayak"),
            _p("moluccan"), _p("champa"), _p("filipino"), _p("tagalog"), _p("visayan"), _p("ilocano"), _p("moro"),
            _p("lumad"),
            # Daic
            _p("thai"), _p("lao"), _p("shan"), _p("zhuang"),
            # Austroasiatic
            _p("vietnamese"), _p("khmer"), _p("mon"), _p("khmu"),
            # Tibeto-Burman
            _p("burmese"), _p("karen"), _p("kachin"), _p("manipuri"), _p("lushai"), _p("naga"),
            # Hispanophone
            _p("filipino_hispanophone"), _p("filipino_mestizo"),
            # Lower results
            _p("cm_indonesian"), _p("cm_pan_malay"),
        ),
        threshold=Threshold("javan", ("language_group_austronesian", "language_group_daic", "language_group_austroasiatic"), 4),
        cross_family=True,
        peers=("east_asian", "indian"),
    ),
    # West African: the Guinean and Sahelian heritages. Hausa leads: the Sahel's trade language. Peer of Pan-Bantu
    # (Tiv, Fang).
    Merge(
        "west_african", "cm_west_african", _new("West African", 170, 120, 0),
        core=(),
        optional=(
            # Volta-Niger
            _p("yoruba"), _p("ibo"), _p("edo"), _p("ewe"), _p("fon"),
            # Mande
            _p("mande"), _p("bambara"), _p("dyula"),
            # Chadic
            _p("hausa"),
            # The rest
            _p("akan"), _p("kru"), _p("bassa"), _p("mossi"), _p("fulbe"), _p("wolof"), _p("senufo"), _p("songhai"),
            _p("kanuri"), _p("teda"), _p("baguirmi"), _p("sara"), _p("ibibio"), _p("kissi"), _p("tiv"), _p("fang"),
        ),
        threshold=Threshold("hausa", ("language_group_volta_niger", "language_group_mande", "language_group_chadic"), 4),
        cross_family=True,
        peers=("pan_bantu",),
    ),
    # The indigenous merges (cross-family spec section 9.5): tier 4's rules with tier 2's technology and years
    # (tech_tier=2), since their shared identities formed in the 20th century through a colonial common language and
    # shared struggle, not through translation. Only a country with one of their cultures as a primary culture starts
    # one, so never a settler state. Every culture shares the lead's heritage group, so none is set by hand.
    # Native American: the nine North American heritages. Algonquian leads: the language family of Tecumseh's
    # confederacy, which the pillars follow (Algic, Siouan, Iroquoian). Metis (a Romance language, Subarctic heritage)
    # is in by heritage.
    Merge(
        "native_american", "cm_native_american", _new("Native American", 190, 80, 30),
        core=(),
        optional=(
            # Algic
            _p("algonquian"), _p("cree"),
            # Siouan
            _p("siouan"), _p("dakota"),
            # Iroquoian
            _p("iroquoian"), _p("cherokee"),
            # The rest
            _p("muskogean"), _p("caddoan"), _p("comanche"), _p("apache"), _p("navajo"), _p("pueblo"), _p("oodham"),
            _p("paiute"), _p("nez_perce"), _p("salish"), _p("hokan"), _p("athabaskan"), _p("inuit"), _p("metis"),
        ),
        threshold=Threshold("algonquian", ("language_group_algic", "language_group_siouan", "language_group_iroquoian"), 4),
        cross_family=True,
        tech_tier=2,
    ),
    # Mesoamerican: the Mesoamerican heritage, Uto-Aztecan, Mayan and Oto-Manguean. Nahua leads. The Pan-Maya movement
    # is the nearest modern parallel.
    Merge(
        "mesoamerican", "cm_mesoamerican", _new("Mesoamerican", 150, 200, 80),
        core=(),
        optional=(_p("nahua"), _p("mayan"), _p("zapotec"), _p("mixtec"), _p("tarascan")),
        threshold=Threshold("nahua", ("language_group_uto_aztecan", "language_group_mayan", "language_group_oto_manguean"), 4),
        cross_family=True,
        tech_tier=2,
    ),
    # Native South American: the Andean, Amazonian, Atlantic, Guarani, Patagonian and Caribbean heritages, Quechuan and
    # Tupian (the designer's pillars). Quechua leads.
    Merge(
        "native_south_american", "cm_native_south_american", _new("Native South American", 140, 60, 20),
        core=(),
        optional=(
            _p("quechua"), _p("aimara"), _p("muisca"), _p("amazonian"), _p("tupinamba"), _p("guarani"),
            _p("patagonian"), _p("guajiro"), _p("miskito"), _p("cariban"),
        ),
        threshold=Threshold("quechua", ("language_group_quechuan", "language_group_tupian"), 4),
        cross_family=True,
        tech_tier=2,
    ),
    # Siberian: the Siberian heritage, Turkic and Tungusic. Yakut leads. Russia cannot start it, since no Siberian
    # culture is a Russian primary culture; the nearest modern parallel is the association of the small-numbered
    # indigenous peoples of the North (1990).
    Merge(
        "siberian", "cm_siberian", _new("Siberian", 60, 200, 230),
        core=(),
        optional=(_p("yakut"), _p("tuvan"), _p("evenki"), _p("chukchi"), _p("ugrian")),
        threshold=Threshold("yakut", ("language_group_turkic", "language_group_tungusic"), 4),
        cross_family=True,
        tech_tier=2,
    ),
    # Pan-Asian, the capstone (cross-family spec section 8): East Asian and Southeast Asian are its two pillars
    # (Threshold pillars "merge:<key>"), each met when the cultures of that merge's roster and its result that qualify
    # hold half its homeland population (te_cm_th_capstone_pillar_share), and it waits until one of the two is complete
    # (the milestone gate). While the other runs, its cultures are taken and the capstone waits. Han leads; every
    # culture outside the East Asian heritage group is tier 4 by hand (Southeast Asian heritage, and Manchu). Chains
    # reach depth four here (Javan, Indonesian, Pan-Malay, Southeast Asian, Pan-Asian). Peer of Indian (Manipuri,
    # Lushai, Naga, through Southeast Asian's roster).
    Merge(
        "pan_asian", "cm_pan_asian", _new("Pan-Asian", 200, 60, 200),
        core=(),
        optional=(
            # East Asian
            _p("han"), _p("yue"), _p("min"), _p("hakka"), _p("japanese"), _p("ryukyuan"), _p("korean"), _p("miao"),
            _p("yi"),
            _p("vietnamese", tier=4), _p("zhuang", tier=4), _p("manchu", tier=4),
            # Southeast Asian
            _p("javan", tier=4), _p("malay", tier=4), _p("sumatran", tier=4), _p("bornean", tier=4),
            _p("balinese", tier=4), _p("batak", tier=4), _p("dayak", tier=4), _p("moluccan", tier=4),
            _p("champa", tier=4), _p("filipino", tier=4), _p("tagalog", tier=4), _p("visayan", tier=4),
            _p("ilocano", tier=4), _p("moro", tier=4), _p("lumad", tier=4), _p("thai", tier=4), _p("lao", tier=4),
            _p("shan", tier=4), _p("khmer", tier=4), _p("mon", tier=4), _p("khmu", tier=4), _p("burmese", tier=4),
            _p("karen", tier=4), _p("kachin", tier=4), _p("manipuri", tier=4), _p("lushai", tier=4),
            _p("naga", tier=4), _p("filipino_hispanophone", tier=4), _p("filipino_mestizo", tier=4),
            # Lower results
            _p("cm_indonesian", tier=4), _p("cm_pan_malay", tier=4), _p("cm_east_asian"),
            _p("cm_southeast_asian", tier=4),
        ),
        gate=GATE_ASIAN_PEER_COMPLETE,
        threshold=Threshold("han", ("merge:east_asian", "merge:southeast_asian"), 4,
                            pillar_share="te_cm_th_capstone_pillar_share"),
        cross_family=True,
        peers=("indian",),
    ),
)

_BY_KEY = {m.key: m for m in MERGES}


def merge_by_key(key: str) -> Merge:
    try:
        return _BY_KEY[key]
    except KeyError:
        raise KeyError("no culture merge with key %r" % key) from None


def parts_of(result: str) -> set[str]:
    """Every culture that fills a slot of a merge whose result is ``result``, the
    result itself left out (an absorb merge's result is its own first core part).

    A slot with alternatives (Anglophone's ``yankee`` / ``cm_american``) gives
    all of them. Merges that share a result add their parts together.
    """
    return {
        c
        for m in MERGES
        if m.result == result
        for p in m.core + m.optional
        for c in p.cultures
        if c != result
    }


def successors_of(culture: str) -> set[str]:
    """The cultures a part's pops can end up in: the result of every merge the
    culture is a part of, and those results' own results, down the chain.

    ``corsican`` gives ``{cm_italian, cm_latin}``, and ``scottish`` ``{british,
    cm_anglophone}``. A culture is never its own successor, so an absorb merge's
    result (``french``) is skipped in its own merge but still gets the next
    link (``cm_latin``). It is empty for a culture no merge folds away
    (``hungarian``).

    This is the whole chain on purpose. A pop-level read (``has_pop_culture``)
    follows the pops, and they change culture at every link, so the test must
    name every result that can hold them. A country-level read
    (``country_has_primary_culture``) follows the primary cultures, and a
    switched part leaves those once nothing is tied to it (owner, 2026-11-09;
    ``culture_merge_primary_ledger``), so it needs the results as well, unless
    it is flavor that should not pass to the wider people:
    ``test_culture_merge_mod_refs`` lets a line decline a result with a
    ``REVIEWED`` comment and a reason, and that name then goes dark with the
    part. The formables' definition lists and the restated vanilla triggers
    are built from this chain too.
    """
    found: set[str] = set()
    frontier = [culture]
    for _ in range(_MAX_RESULT_CHAIN):
        nxt = []
        for c in frontier:
            for m in MERGES:
                if m.result == c:
                    continue
                if any(c in p.cultures for p in m.core + m.optional) and m.result not in found and m.result != culture:
                    found.add(m.result)
                    nxt.append(m.result)
        if not nxt:
            break
        frontier = nxt
    return found


# ---------------------------------------------------------------------------
# Traits
# ---------------------------------------------------------------------------


def unwrap(value):
    """Strip the ("=", x) pair the parser wraps every value in. A key the file
    writes more than once comes back as a list of such pairs, which this leaves
    alone."""
    while isinstance(value, (list, tuple)) and len(value) == 2 and value[0] in ("=", "?="):
        value = value[1]
    return value


def culture_traits(culture, cultures, merges, depth=0):
    """(heritage, language) of a culture, or None when it is unknown.

    A ``cm_`` result counts as having its merge's first core part's traits.
    """
    body = cultures.get(culture) if culture != TRAITS_KEY else None
    if body is not None:
        body = unwrap(body)
        if isinstance(body, dict):
            return unwrap(body.get("heritage")), unwrap(body.get("language"))
        return None
    if depth < _MAX_RESULT_CHAIN:
        for m in merges:
            if m.new is not None and m.result == culture:
                return culture_traits(first_culture(m), cultures, merges, depth + 1)
    return None


def trait_group(trait, cultures):
    """The trait_group of a language or heritage trait (language_group_romance,
    heritage_group_european), or None for an unknown trait."""
    traits = unwrap(cultures.get(TRAITS_KEY)) or {}
    entry = unwrap(traits.get(trait)) if trait else None
    if isinstance(entry, dict):
        entry = unwrap(entry.get("trait_group"))
    return entry if isinstance(entry, str) else None


def _slot_of(merge: Merge, culture: str) -> Part:
    for part in merge.core + merge.optional:
        if culture in part.cultures:
            return part
    raise ValueError("%s is not a part of the %s merge" % (culture, merge.key))


def derive_tier(merge: Merge, culture: str, cultures: dict, merges: tuple[Merge, ...] | None = None) -> int:
    """How close a part is to the merge's core parts: 1, 2 or 3.

    The hand-set tier if the roster gives one. Otherwise it is measured against
    every core part other than its own slot (a hand-set core part still counts
    as a neighbor; the slot is excluded whole, so Yankee and ``cm_american``,
    which fill one slot, don't make each other tier 1):

    * 1: shares a language with a core part that also shares its heritage;
    * 2: shares a language, but no such core part has its heritage;
    * 3: shares only a language group;
    * 4: shares no language group, but the heritage group of a core part
      (cross-family spec section 6).

    Raises ValueError for a culture outside the merge, or one sharing neither
    with any core part (``validate`` reports the latter).
    """
    merges = MERGES if merges is None else merges
    slot = _slot_of(merge, culture)
    if slot.tier is not None:
        return slot.tier
    if merge.threshold is not None:
        # Every part of a threshold merge has the merge's tier (cross-family spec section 7): its cultures qualify on
        # one rule, as one roster, and a part's closeness to some other part means nothing without a core.
        return merge.threshold.tier
    refs = [c for p in merge.core if p is not slot for c in p.cultures]
    mine = culture_traits(culture, cultures, merges)
    if mine is None:
        raise ValueError("%s: no traits for %s" % (merge.key, culture))
    heritage, language = mine
    group = trait_group(language, cultures)
    heritage_group = trait_group(heritage, cultures)
    tier = None
    for ref in refs:
        theirs = culture_traits(ref, cultures, merges)
        if theirs is None:
            raise ValueError("%s: no traits for %s" % (merge.key, ref))
        if theirs[1] == language:
            if theirs[0] == heritage:
                return 1
            tier = 2
        elif (tier is None or tier > 3) and group is not None and trait_group(theirs[1], cultures) == group:
            tier = 3
        elif tier is None and heritage_group is not None and trait_group(theirs[0], cultures) == heritage_group:
            tier = 4
    if tier is None:
        raise ValueError("%s: %s shares no language group or heritage group with the core parts" % (merge.key, culture))
    return tier


def pillars_of(culture: str, cultures: dict, merges: tuple[Merge, ...] | None = None) -> set[str]:
    """The trait keys a culture can stand for as a threshold merge's pillar: its language, its heritage and its
    language family (a result counts as its first culture, ``culture_traits``)."""
    merges = MERGES if merges is None else merges
    traits = culture_traits(culture, cultures, merges)
    if traits is None:
        return set()
    heritage, language = traits
    peers = {"merge:%s" % m.key for m in merges
             if m.result == culture or any(culture in p.cultures for p in m.core + m.optional)}
    return {t for t in (heritage, language, trait_group(language, cultures)) if t} | peers


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def validate(cultures: dict, merges: tuple[Merge, ...] | None = None) -> list[str]:
    """Errors in the roster against vanilla's cultures, [] when it is clean.

    ``cultures`` is the parsed Cultures dict (id -> body with heritage and
    language), with the Discrimination Traits dict under ``"__traits__"``. Pass
    vanilla alone: a ``cm_`` culture the mod already generates would read as
    defined twice. ``merges`` defaults to the roster; tests pass a modified one.
    """
    merges = MERGES if merges is None else merges
    errors: list[str] = []
    vanilla = {c for c in cultures if c != TRAITS_KEY}
    new_results = {m.result for m in merges if m.new is not None}
    keys = [m.key for m in merges]
    for key in sorted({k for k in keys if keys.count(k) > 1}):
        errors.append("merge key %s is used twice" % key)

    for m in merges:
        where = m.key
        if m.threshold is not None:
            th = m.threshold
            if m.core or not m.optional or m.new is None:
                errors.append("%s: a threshold merge makes a new culture from optional parts alone, with no core" % where)
                continue
            if th.lead not in {c for p in m.optional for c in p.cultures}:
                errors.append("%s: lead %s is not a part of the merge" % (where, th.lead))
            if th.tier not in (3, 4) or not th.pillars:
                errors.append("%s: a threshold merge needs tier 3 or 4 and at least one pillar" % where)
            if any(len(p.cultures) != 1 for p in m.optional):
                errors.append("%s: a threshold merge's part is one culture; a lower result is a part of its own" % where)
            if m.components or any(p.wait_for for p in m.optional):
                errors.append("%s: a threshold merge has no components and no waits" % where)
            if m.tech_tier is not None and (th.tier != 4 or m.tech_tier not in (1, 2, 3)):
                errors.append("%s: tech_tier lowers a tier 4 threshold merge's technology to tier 1, 2 or 3" % where)
            for pillar in th.pillars:
                if not any(pillar in pillars_of(c, cultures, merges) for p in m.optional for c in p.cultures):
                    errors.append("%s: no part belongs to pillar %s" % (where, pillar))
        elif m.tech_tier is not None:
            errors.append("%s: only a threshold merge takes a tech_tier" % where)
            continue
        elif not m.core or any(not p.cultures for p in m.core + m.optional):
            errors.append("%s: core parts, and every part's cultures, must not be empty" % where)
            continue

        if m.new is None:
            if m.result != m.core[0].cultures[0]:
                errors.append("%s: an absorb merge's result %s must be its first core part" % (where, m.result))
            if m.result not in vanilla:
                errors.append("%s: absorb result %s is not a vanilla culture" % (where, m.result))
        else:
            if m.result != "cm_" + m.key:
                errors.append("%s: a new culture's id must be cm_%s, not %s" % (where, m.key, m.result))
            if m.result in vanilla:
                errors.append("%s: vanilla already defines %s" % (where, m.result))
            color = m.new.color
            if len(color) != 3 or not all(isinstance(v, int) and 0 <= v <= 255 for v in color):
                errors.append("%s: color %r is not three 0-255 integers" % (where, color))

        seen: set[str] = set()
        for part in m.core + m.optional:
            if part.tier not in (None, 1, 2, 3, 4):
                errors.append("%s: tier %r on %s is not 1, 2, 3 or 4" % (where, part.tier, "/".join(part.cultures)))
            for c in part.cultures:
                if c in seen:
                    errors.append("%s: %s is in two slots" % (where, c))
                seen.add(c)
                if c == m.result and m.new is not None:
                    errors.append("%s: %s is the merge's own result" % (where, c))
                elif c not in vanilla and c not in new_results:
                    errors.append("%s: %s is not a vanilla culture or a merge result" % (where, c))

        gates = ([m.gate] if m.gate else []) + [p.gate for p in m.core + m.optional if p.gate]
        for gate in gates:
            if not gate.trigger.startswith("te_cm_gate_"):
                errors.append("%s: gate trigger %s must be a te_cm_gate_ trigger" % (where, gate.trigger))
            if not gate.clause or gate.clause[-1] == "." or not gate.why.endswith("."):
                errors.append("%s: gate %s needs a clause with no full stop and a why sentence" % (where, gate.trigger))
        for part in m.core:
            if part.gate:
                # A core part's gate would belong in core_ok, the start and the whole-merge stall: that is the merge's gate.
                errors.append("%s: a gate on core part %s; give the merge the gate" % (where, "/".join(part.cultures)))
        for part in m.optional:
            if part.gate and part.gate.milestone:
                errors.append("%s: optional part %s has a milestone gate; only a standing one gates a part" % (where, "/".join(part.cultures)))

        for comp in m.components:
            if comp not in keys:
                errors.append("%s: component %s is not a merge key" % (where, comp))
            elif comp == m.key:
                errors.append("%s: a merge can't be its own component" % where)

        # A threshold merge's parts share the lead's language family at tier 3, its heritage group at tier 4.
        if m.threshold is not None:
            lead = culture_traits(m.threshold.lead, cultures, merges)
            for part in m.optional:
                for c in part.cultures:
                    traits = culture_traits(c, cultures, merges)
                    if lead is None or traits is None or part.tier == 4:
                        continue
                    index = 1 if m.threshold.tier == 3 else 0
                    if trait_group(traits[index], cultures) != trait_group(lead[index], cultures):
                        errors.append("%s: %s shares no %s with the lead %s" % (
                            where, c, "language family" if index else "heritage group", m.threshold.lead))
        # A part with no language group in common with a core part is cross-family: tier 4 when it shares a heritage
        # group with one, or is set to tier 4 by hand; an error otherwise.
        for part in m.core + m.optional:
            ref_traits = [
                t
                for p in m.core
                if p is not part
                for c in p.cultures
                for t in [culture_traits(c, cultures, merges)]
                if t is not None
            ]
            ref_groups = {trait_group(t[1], cultures) for t in ref_traits} - {None}
            ref_heritage_groups = {trait_group(t[0], cultures) for t in ref_traits} - {None}
            for c in part.cultures:
                traits = culture_traits(c, cultures, merges)
                if traits is None or not ref_groups:
                    continue  # unknown culture, already reported
                group = trait_group(traits[1], cultures)
                if group is None:
                    errors.append("%s: %s has no language group" % (where, c))
                elif group not in ref_groups and part.tier != 4 \
                        and trait_group(traits[0], cultures) not in ref_heritage_groups:
                    errors.append("%s: %s shares no language group or heritage group with the core parts, and is not set "
                                  "to tier 4 by hand" % (where, c))

        # The second rule pauses exactly the merges that start at tier 4.
        try:
            starts = m.threshold.tier if m.threshold else max(derive_tier(m, p.cultures[0], cultures, merges) for p in m.core)
        except ValueError:
            starts = None  # reported above
        if starts is not None and m.cross_family != (starts == 4):
            if m.cross_family:
                errors.append("%s: marked cross_family but the merge starts at tier %d" % (where, starts))
        # A cross-family part (tier 4) belongs only in a cross-family merge, which the second rule pauses.
        if not m.cross_family:
            for part in m.core + m.optional:
                for c in part.cultures:
                    try:
                        tier = derive_tier(m, c, cultures, merges)
                    except ValueError:
                        continue  # reported above
                    if tier == 4:
                        errors.append("%s: %s is cross-family (tier 4), but the merge is not marked cross_family"
                                      % (where, c))

    # Two merges that share a culture: a lower and a higher one (one lists the other's result), or declared peers on
    # both sides (cross-family spec section 8).
    by_key = {m.key: m for m in merges}
    for m in merges:
        for peer in m.peers:
            other = by_key.get(peer)
            if other is None:
                errors.append("%s: peer %s is not a merge key" % (m.key, peer))
            elif m.key not in other.peers:
                errors.append("%s: peer %s does not name %s back" % (m.key, peer, m.key))
    for i, a in enumerate(merges):
        for b in merges[i + 1:]:
            common = {c for p in a.core + a.optional for c in p.cultures} & {c for p in b.core + b.optional for c in p.cultures}
            if not common:
                continue
            a_in_b = any(a.result in p.cultures for p in b.core + b.optional)
            b_in_a = any(b.result in p.cultures for p in a.core + a.optional)
            peers = b.key in a.peers
            if peers and (a_in_b or b_in_a):
                errors.append("%s and %s are declared peers, but one lists the other's result" % (a.key, b.key))
            elif not peers and not (a_in_b or b_in_a):
                errors.append("%s and %s share %s but are neither a lower and a higher merge nor declared peers"
                              % (a.key, b.key, ", ".join(sorted(common))))
    return errors
