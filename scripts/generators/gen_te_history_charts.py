"""Generate the history charts, each at the panel's size and the full-screen
viewer's, from one registry (spec
docs/superpowers/specs/2026-11-02-charts-help-national-info-design.md § 4.3).

    python3 scripts/generators/gen_te_history_charts.py           # write the file
    python3 scripts/generators/gen_te_history_charts.py --check   # exit 1 if stale

Writes gui/te_history_charts_generated.gui. Never edit that file: edit CHARTS,
the size tables or a fragment in scripts/generators/te_history_charts/, and
run this script. test_te_history_charts.py fails while the committed file is
stale. A manual generator, kept out of POST_LOAD_REGENERATORS (as
gen_te_systems_window.py), so a reload never rewrites the charts.

THE SHAPE. Each chart is two wrapper types:

    te_hist_<id>        the panel's size (SMALL); the chart's section, still
                        hand-written, instances it where the chart sits
    te_hist_<id>_large  the full-screen viewer's (LARGE)

each a plain flowcontainer holding one te_history_chart instance with its
blockoverrides inline. That is the shape that draws: gotcha #37 was a type
derived from te_history_plot, which this is not. The wrapper is a column,
centered, at the chart's fixed width (Dims.width; THE WIDTH IS FIXED below),
so every chart in a section shares one left edge, as before the registry. A
chart shown only for some countries keeps its own visible on the section's
instance of the wrapper, so a hidden chart leaves no spacing
behind; Chart.shown records it (test_te_history_charts.py holds the section
to it). The viewer leaves it out: see THE GATE AND NOTHING ELSE below.

A FRAGMENT is one chart's te_history_chart instance as it stood in its section,
dedented, with each size a placeholder. Fragments live one file a system,
te_history_charts/<system>.gui.in, each opened by an "@fragment <name>" line:

    ${frame}            the frame (plot_size): "<width> <height>"
    ${bars_<v>}         a bar's width while the chart's range variable is v
    ${bar_h}            the bars' height
    ${box_h}            Demographics: the box the bars sit in under the pip lane
    ${zero_y:<f>}       a hand-placed zero line's y, f of the way up the bars
    ${thin:<x>}         a cap or floor of x in the axis's units, x at SMALL and
    ${thin:<a>+<x>}     thinned by the bars' height ratio at LARGE, so it draws
                        as many pixels; a + x is a floor above the axis's min a
    ${<param>}          a chart's own params (the Reserve's goods share one
                        fragment through ${good})
    ${plots}            alone on a line, in a fragment's own plot_layouts: the
                        three plots (plot_layouts below), at the line's indent

THE PLOTS ARE GENERATED, every chart's at both sizes (plot_layouts): the
te_history_plots of each range, built only while its range is shown, each with
the datamodel and the age test it reads. A shorter range's plot reads only the
store's last samples, DataModelLast( <list>, '(int32)<n>' ), and keeps the age
test on each (a gap in the store can't let an older one in); the longest
range's reads the whole store and tests nothing, as the store holds no more
than it shows. A shorter range has a second plot for a store that holds fewer
samples than the range (a new game's first years, a power newly tracked): it
reads the whole store, as the longest does, with the age test. The two take
turns on the store's size (Store.holds), because DataModelLast asked for more
than a list holds logs "Trying to reshape data model with negative offset"
every frame, for every chart on screen (seen 2026-11-24 in a game of January
1836: 300 to 430 error lines a second with Banking's History open). Which range an unset variable means is Range.default, for the
monthly charts DEFAULT_RANGE, the one place it is decided: the plots' visible
and every range button's enabled (range_row) follow it. Where the samples live
and how old one is: the chart's Store (STORES). So no fragment carries
sample_datamodel, sample_visible or a te_history_plot (_validate).

At SMALL every placeholder gives back the literal it replaced. The generator
adds the blockoverrides a fragment doesn't carry where the size differs from
te_history_chart's own defaults (which are SMALL's monthly): at LARGE, a
monthly chart's frame, bars and widths, an annual chart's widths. At SMALL it
adds only the open button beside the title (chart_open, which opens the
chart's viewer) and the title's width beside it (open_overrides), and an
annual chart's width (chart_width, its text being wider than its frame), so
the panel's charts are otherwise the fragments' text. The large wrapper leaves out
the fragment's whole-line comments, which describe the panel's size, but a
`# world:` line (WORLD), which marks the read under it.

ADDING A CHART: record the series (history_charts.md), add its fragment to its
system's file, a Chart line below, instance te_hist_<id> in its section, then
run this script.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
GUI_OUT = ROOT / "gui" / "te_history_charts_generated.gui"
FRAGMENTS = Path(__file__).resolve().parent / "te_history_charts"
BOM = b"\xef\xbb\xbf"   # exactly one, as every .gui carries

KINDS = ("monthly", "annual", "annual_pips", "annual_flat")


# --- the sizes ------------------------------------------------------------------

@dataclass(frozen=True)
class Dims:
    """One kind of chart at one size.

    plot     the widest the bars of a full range may be: each range's bars are its plot over its
             samples, rounded down to a whole pixel, and what is left is padded to either side
             (bars, pads)
    left     the frame's left of the bars: 8, or 48 where axis labels sit there
    frame    plot_size: left + plot + te_history_plot's 8 px right margin, and the
             height (the bars' box, plus the pip lane over it for annual_pips)
    bar_h    the bars' height, 6 px clear of their box's top and bottom
    box_h    annual_pips: the box the bars sit in, at the frame's foot
    text_w   the legend's max_width (chart_text_width)
    title_w  the title's max_width (chart_title_width): on the panel, the
             legend's less the open button and its gap beside the title
    empty_w  the empty state's max_width (empty_width)
    width    (derived) the chart's fixed width (chart_width), and its
             wrapper's: the frame or the text over it, whichever is wider
    """
    plot: int
    left: int
    frame: tuple[int, int]
    bar_h: int
    text_w: int
    title_w: int
    empty_w: int
    box_h: int | None = None

    @property
    def width(self) -> int:
        return max(self.frame[0], TEXT_MARGIN + self.text_w)


@dataclass(frozen=True)
class Size:
    name: str
    suffix: str                       # the wrapper's name after te_hist_<id>
    kinds: dict = field(hash=False)   # kind -> Dims

    def __getitem__(self, kind: str) -> Dims:
        return self.kinds[kind]


# The open button beside a panel chart's title (te_chart_open_button, charts PR
# C2): its side, and the title row's spacing before it.
OPEN_BUTTON = 24
OPEN_GAP = 4
TITLE_W = 484   # te_history_chart's chart_title_width default
TEXT_MARGIN = 4   # the margin_left of te_history_chart's title and legend column
PLOT_MARGIN = 8   # te_history_plot's margin_right (its plot_margin block's default), and the frame's 8 beside the bars

# THE WIDTH IS FIXED (Dims.width), on the chart (block "chart_width") and on its
# wrapper. C1's wrapper, sized by its content, was centered in its column at the
# width of the chart's text alone, the plot left out, so each chart sat half its
# plot's excess over its text right of where it belonged, and the short-titled
# ones ran out of the panel (gui_modding_guide.md gotcha #46). Only the wrapper
# centers: the chart (te_history_chart) has no anchor and sits at its left.

# The panel's size: today's literals. The monthly row is te_history_chart's own
# defaults (test_te_history_charts.py holds the type to it), but for the title,
# which the open button narrows from the type's 484 to 456.
SMALL = Size("small", "", {
    "monthly": Dims(plot=480, left=8, frame=(496, 96), bar_h=84, text_w=484, title_w=456, empty_w=420),
    "annual": Dims(plot=400, left=48, frame=(456, 180), bar_h=168, text_w=484, title_w=456, empty_w=420),
    "annual_pips": Dims(plot=400, left=48, frame=(456, 132), bar_h=84, text_w=484, title_w=456, empty_w=420,
                        box_h=96),
    # A year a bar in a monthly chart's frame (Global Warming's, 2026-12-15): 5 / 20 / 100
    # years at 96 / 24 / 4 px, the 100 years' 400 px padded 40 to either side (bars, pads).
    "annual_flat": Dims(plot=480, left=8, frame=(496, 96), bar_h=84, text_w=484, title_w=456, empty_w=420),
})

# The viewer's: one plot width for every chart, 1680, the bars 336 tall (the
# owner, 2026-12-08: "we can fairly size for at least 1920x1080 ... can't we just
# pad?"). 1680 is the widest plot whose annual popup, 1680 + 56 + the shell's 98,
# is the 1840 the Private Actors window is, and it divides 240 / 60 / 12 months
# and 20 / 5 years, so only the 100-year range is padded: its bars are 16 px,
# 1600 of the 1680, and 40 px is left to either side (bars). Before it the plot
# was 1200, which every range's samples divide (owner call 7), and the popup 1320.
# The legend and the empty state's width follow the frame (the text 12 in from
# it, as before), the title keeps the type's 484 (no button beside it, and no
# title comes near it).
LARGE = Size("large", "_large", {
    "monthly": Dims(plot=1680, left=8, frame=(1696, 348), bar_h=336, text_w=1684, title_w=484, empty_w=1000),
    "annual": Dims(plot=1680, left=48, frame=(1736, 348), bar_h=336, text_w=1724, title_w=484, empty_w=1000),
    "annual_pips": Dims(plot=1680, left=48, frame=(1736, 384), bar_h=336, text_w=1724, title_w=484, empty_w=1000,
                        box_h=348),
    "annual_flat": Dims(plot=1680, left=8, frame=(1696, 348), bar_h=336, text_w=1684, title_w=484, empty_w=1000),
})

SIZES = (SMALL, LARGE)
PIP_LANE = 36   # annual_pips: the frame's height over the bars' box. te_demog_hist_pips places its pips
                # at fixed offsets above the bars' top (te_demographics_widgets.gui), which land in the lane
                # only while it is 36 px and the bars 6 px clear of their box, at both sizes


# --- the ranges -----------------------------------------------------------------

@dataclass(frozen=True)
class Range:
    """A range variable the charts of a kind share (a GetVariableSystem value).

    values   the three buttons' values, shortest first
    samples  how many samples each shows (months or years)
    labels   the three buttons' loc keys
    button_w the buttons' width (te_history_range_button's size)
    default  the value an unset variable means: the plot shown, the button pressed
    """
    var: str
    values: tuple[str, str, str]
    samples: tuple[int, int, int]
    labels: tuple[str, str, str]
    button_w: int
    default: str

    def shown(self, value: str) -> str:
        """The test that the value's range is the one shown: the default's
        while no other value is set, any other's while it is."""
        others = [v for v in self.values if v != self.default]
        if value == self.default:
            return f"Not( Or( {_has(self.var, others[0])}, {_has(self.var, others[1])} ) )"
        return _has(self.var, value)


# The monthly charts' range while te_hist_range is unset: 5 years (2026-11-24;
# it was 20, the whole store). With 20 years stored, a History section open on
# 20 Years drew 24 frames a second and on 5 Years 47 (Banking's tab,
# docs/audits/late_game_performance.md, "The history charts"). Any of "1", "5",
# "20"; the sections' hand-written range buttons follow it by hand
# (test_te_history_charts.ViewerTest holds them to the viewer's row).
DEFAULT_RANGE = "5"

RANGES = {
    "te_hist_range": Range("te_hist_range", ("1", "5", "20"), (12, 60, 240),
                           ("te_hist_range_1y", "te_hist_range_5y", "te_hist_range_20y"), 72, DEFAULT_RANGE),
    "te_demog_hist_range": Range("te_demog_hist_range", ("5", "20", "100"), (5, 20, 100),
                                 ("te_hist_range_5y", "te_hist_range_20y", "te_demog_hist_range_100y"), 96, "100"),
    "ch_model_hist_range": Range("ch_model_hist_range", ("5", "20", "100"), (5, 20, 100),
                                 ("ch_model_hist_range_5", "ch_model_hist_range_20", "ch_model_hist_range_100"), 96,
                                 "100"),
    "te_yhist_range": Range("te_yhist_range", ("5", "20", "100"), (5, 20, 100),
                           ("te_hist_range_5y", "te_hist_range_20y", "te_demog_hist_range_100y"), 96, "100"),
}


@dataclass(frozen=True)
class Store:
    """Where a chart's samples live, oldest first (each store's pruner re-sorts
    it after an eviction: history_charts.md), and how old one is.

    samples  the list, as a datamodel reads it
    now      the script value for this month or year, in the index's units
    index    the container's variable holding its own month or year
    idle     the script value for the newest sample's age, in the same units
    """
    samples: str
    now: str
    index: str
    idle: str

    def age(self) -> str:
        return f"Subtract_CFixedPoint( {self.now}, ScriptContainer.GetVariableValue( '{self.index}' ) )"

    def holds(self, n: int, yes: bool = True) -> str:
        """The test that the store holds at least n samples (yes) or fewer
        (not yes): vanilla's own pair on a list's size
        (building_details_panel.gui, Building.GetCombatUnitTypes)."""
        op = "GreaterThanOrEqualTo_int32" if yes else "LessThan_int32"
        return f"{op}( GetDataModelSize( {self.samples} ), '(int32){n}' )"


STORES = {
    # monthly, every country's (te_history_effects.txt): 240 at most, 20 years
    "te_hist": Store("Country.MakeScope.GetList('te_hist')",
                     "Country.MakeScope.ScriptValue( 'te_history_month_index' )", "te_hist_i", "te_history_idle_months"),
    # Demographics' yearly census history (te_demog_history_effects.txt): 100 at most
    "te_dg_hist": Store("Country.MakeScope.GetList('te_dg_hist')",
                        "Country.MakeScope.ScriptValue( 'te_history_current_year' )", "te_hist_i",
                        "te_history_idle_census_years"),
    # Cultural Hegemony's world models, once on a global container
    # (te_history_cultural_hegemony_effects.txt): 100 at most
    "ch_model_hist": Store("GetGlobalVariable('ch_model_hist_store').GetList('ch_model_hist')",
                           "Country.MakeScope.ScriptValue( 'te_history_current_year' )", "te_hist_y",
                           "te_history_idle_model_years"),
    # the slow series' shared yearly store (te_history_yearly_effects.txt): 100 at most
    "te_yhist": Store("Country.MakeScope.GetList('te_yhist')",
                        "Country.MakeScope.ScriptValue( 'te_history_current_year' )", "te_hist_i",
                        "te_history_idle_years"),
}


def bars(dims: Dims, rng: Range) -> dict[str, int]:
    """A bar's width at each of the range's values: the plot over its samples,
    to a whole pixel (the engine lays a flow of fixed widths: a bar of 7.5 would
    draw as 7 or 8 unevenly). A range whose samples don't divide the plot is
    narrower than it, by pads(); a plot too narrow for a pixel a bar is an error."""
    out = {}
    for value, n in zip(rng.values, rng.samples):
        if dims.plot < n:
            raise ValueError(f"{rng.var}={value}: a {dims.plot} px plot can't give {n} samples a pixel each")
        out[value] = dims.plot // n
    return out


def pads(dims: Dims, rng: Range) -> dict[str, int]:
    """What each range's bars leave of the plot when full: the plot less its
    samples at their width. Half of it, rounded down, is added to the plot's
    right margin (plot_margin) and the rest is left of the bars, so the bars sit
    in the middle of the frame, the odd pixel at the left."""
    return {value: dims.plot - n * width
            for (value, width), n in zip(bars(dims, rng).items(), rng.samples)}


# --- the registry ---------------------------------------------------------------

@dataclass(frozen=True)
class Chart:
    """One history chart.

    id        te_hist_<id> and te_hist_<id>_large; the viewer's popup key (C2)
    system    its tab (gen_te_systems_window.TABS' key) and its fragment file
    kind      monthly, annual, annual_pips (annual with a pip lane over the bars) or
              annual_flat (a year a bar in a monthly chart's frame)
    fragment  its name in the system's fragment file
    entry     the journal entry the viewer reads through GetPlayerJournalEntry
              (None: Demographics, which reads Country)
    gate      the viewer's scope-free gate: the tab's scripted GUI, on a parent
              of the entry's datacontext (gotcha #29)
    range     its range variable (RANGES)
    params    the names the fragment substitutes, as (name, value) pairs
    shown     the chart's own visible expression (no brackets), for a chart
              drawn only for some countries, or None. The section's instance of
              the wrapper carries it as visible = "[<shown>]"; the generator
              doesn't emit it.
    store     where its samples live (STORES)
    """
    id: str
    system: str
    kind: str
    fragment: str
    entry: str | None
    gate: str
    range: str
    params: tuple[tuple[str, str], ...] = ()
    shown: str | None = None
    store: str = "te_hist"


def _monthly(system: str, entry: str, gate: str, ids: list[str], shown: dict[str, str] | None = None) -> list[Chart]:
    return [Chart(i, system, "monthly", i, entry, gate, "te_hist_range", shown=(shown or {}).get(i)) for i in ids]


def _yearly(system: str, entry: str, gate: str, ids: list[str]) -> list[Chart]:
    """Charts of the shared yearly store (te_yhist): a year a bar in the monthly
    charts' frame, 5 / 20 / 100 years."""
    return [Chart(i, system, "annual_flat", i, entry, gate, "te_yhist_range", store="te_yhist") for i in ids]


# Banking's charts drawn only for some countries: one policy-rate chart a
# currency (a digital one's axis reaches below 0), and no inflation or exchange
# rate under banking_system_simplified (te_monetary_sguis.txt).
_DIGITAL = "GetScriptedGui('banking_mon_is_digital').IsShown( GuiScope.SetRoot( Country.MakeScope ).End )"
_MONETARY = "GetScriptedGui('banking_mon_system_shown').IsShown( GuiScope.SetRoot( Country.MakeScope ).End )"
BANKING_SHOWN = {"mon_policy": f"Not( {_DIGITAL} )", "mon_policy_digital": _DIGITAL,
                 "mon_inflation": _MONETARY, "mon_fx": _MONETARY}


ST_RES_GOODS = ["grain", "ammunition", "oil", "small_arms", "artillery", "aeroplanes", "tanks", "fertilizer", "copper", "antimatter"]

CHARTS: list[Chart] = (
    _monthly("banking", "je_banking_cycle", "te_budget_banking_tab_sgui",
             ["bank_value", "bank_momentum", "bank_bubble", "mon_policy", "mon_policy_digital",
              "mon_rate_paid", "mon_inflation", "mon_fx"], BANKING_SHOWN)
    + [Chart(f"st_res_{g}", "strategic_reserve", "monthly", "st_res", "je_strategic_reserve",
             "te_market_strategic_reserve_tab_sgui", "te_hist_range", (("good", g),)) for g in ST_RES_GOODS]
    + [Chart(i, "demographics", "annual_pips", i, None, "te_pops_demog_tab_sgui", "te_demog_hist_range",
             store="te_dg_hist")
       for i in ["demog_births_deaths", "demog_migration", "demog_e0", "demog_tfr", "demog_median",
                 "demog_causes", "demog_gini", "demog_wc"]]
    + [Chart("ch_models", "cultural_hegemony", "annual", "ch_models", "je_cultural_hegemony",
             "te_society_ch_tab_sgui", "ch_model_hist_range", store="ch_model_hist")]
    + _yearly("nuclear_weapons", "je_nuclear_program", "te_military_nuclear_tab_sgui", ["nd_taboo", "nd_taboo_tgt"])
    + _yearly("united_nations", "je_united_nations", "te_diplomacy_un_tab_sgui", ["un_auth", "un_target"])
    + _yearly("global_warming", "je_global_warming", "te_market_global_warming_tab_sgui", ["gw_temp", "gw_share"])
    + _monthly("colonial_empire", "je_colonial_empire", "te_window_colonial_empire_tab_sgui",
               ["ce_stability", "ce_drift"])
)

BY_ID = {c.id: c for c in CHARTS}
SYSTEMS = list(dict.fromkeys(c.system for c in CHARTS))


def wrapper_name(chart: Chart, size: Size) -> str:
    return f"te_hist_{chart.id}{size.suffix}"


def popup_key(chart: Chart) -> str:
    """The chart's te_popup value: its open button sets it, its viewer shows on it."""
    return f"chart_{chart.id}"


# --- fragments ------------------------------------------------------------------

MARK = re.compile(r"^@fragment (\w+)$")
PLACEHOLDER = re.compile(r"\$\{(\w+)(?::([^}]*))?\}")
CHART_OPEN = "te_history_chart = {"


def fragments(system: str) -> dict[str, str]:
    """The system's fragments by name: each chart's instance text, dedented."""
    path = FRAGMENTS / f"{system}.gui.in"
    out: dict[str, list[str]] = {}
    current = None
    for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        m = MARK.match(line)
        if m:
            current = m.group(1)
            if current in out:
                raise ValueError(f"{path.name}:{n}: fragment {current} twice")
            out[current] = []
        elif current is not None:
            out[current].append(line)
        elif line.strip() and not line.startswith("#"):
            raise ValueError(f"{path.name}:{n}: text before the first @fragment")
    texts = {}
    for name, lines in out.items():
        while lines and not lines[-1].strip():
            lines.pop()
        if not lines or lines[0] != CHART_OPEN or lines[-1] != "}":
            raise ValueError(f"{path.name}: fragment {name} isn't one te_history_chart instance at column 0")
        texts[name] = "\n".join(lines)
    return texts


def fragment(chart: Chart) -> str:
    return fragments(chart.system)[chart.fragment]


# --- rendering ------------------------------------------------------------------

def _num(d: Decimal) -> str:
    text = format(d.normalize(), "f")
    return "0" if text in ("-0", "0") else text


def _thin(arg: str, ratio: Decimal) -> str:
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)\+(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)", arg)
    if not m:
        raise ValueError(f"${{thin:{arg}}}: write x or a+x")
    base, x = (Decimal(m.group(1)), Decimal(m.group(2))) if m.group(2) else (Decimal(0), Decimal(m.group(3)))
    if ratio == 1:
        return _num(base + x)
    # three places: CFixedPoint's precision, a thousandth of a unit
    return _num((base + x * ratio).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def values(chart: Chart, size: Size) -> dict[str, str]:
    """Each plain placeholder's text for the chart at the size."""
    dims = size[chart.kind]
    out = {"frame": f"{dims.frame[0]} {dims.frame[1]}", "bar_h": str(dims.bar_h),
           "text_w": str(dims.text_w), "empty_w": str(dims.empty_w)}
    if dims.box_h is not None:
        out["box_h"] = str(dims.box_h)
    out.update({f"bars_{v}": str(w) for v, w in bars(dims, RANGES[chart.range]).items()})
    out.update(dict(chart.params))
    return out


PLOTS_LINE = re.compile(r"^(\s*)\$\{plots\}$", re.M)


def substitute(text: str, chart: Chart, size: Size) -> str:
    plain = values(chart, size)
    dims, small = size[chart.kind], SMALL[chart.kind]
    plots = plot_layouts(dims, RANGES[chart.range], STORES[chart.store])
    text = PLOTS_LINE.sub(lambda m: "\n".join(f"{m.group(1)}{ln}" if ln else "" for ln in plots), text)
    ratio = Decimal(small.bar_h) / Decimal(dims.bar_h)

    def one(m: re.Match) -> str:
        name, arg = m.group(1), m.group(2)
        if name == "thin" and arg is not None:
            return _thin(arg, ratio)
        if name == "zero_y" and arg is not None:
            margin = Decimal((dims.box_h or dims.frame[1]) - dims.bar_h) / 2
            return str(-int((margin + Decimal(arg) * dims.bar_h).quantize(Decimal(1), rounding=ROUND_HALF_UP)))
        if arg is None and name in plain:
            return plain[name]
        raise ValueError(f"{chart.id}: unknown placeholder {m.group(0)}")

    out = PLACEHOLDER.sub(one, text)
    if "$" in out:
        raise ValueError(f"{chart.id}: a $ left after substitution")
    return out


def _override(name: str, lines: list[str]) -> list[str]:
    return [f'blockoverride "{name}" {{'] + [f"\t{ln}" if ln else "" for ln in lines] + ["}"]


def fixed_width(width: int) -> list[str]:
    """A flowcontainer's width, fixed whatever its content (vanilla's
    culture_panel.gui list): the chart's and its wrapper's (Dims.width)."""
    return [f"minimumsize = {{ {width} -1 }}", f"maximumsize = {{ {width} -1 }}"]


def plot_layouts(dims: Dims, rng: Range, store: Store) -> list[str]:
    """The chart's plots (THE PLOTS ARE GENERATED): each range's, shown while
    it is the range shown (Range.shown), its bars a full range's width. The
    longest range's one plot reads the whole store and tests nothing. A shorter
    range has two, which take turns on the store's size (Store.holds): one
    reads the store's last samples, while the store holds the range; the other
    reads the whole store, while it holds less, since DataModelLast asked for
    more than a list holds logs an error every frame. Both test each sample's
    age."""
    widths = bars(dims, rng)
    pad = pads(dims, rng)
    out = []
    for v, n in zip(rng.values, rng.samples):
        shown = rng.shown(v)
        if v == rng.values[-1]:
            plots = [(shown, f"[{store.samples}]", False)]
        else:
            plots = [(f"And( {shown}, {store.holds(n)} )", f"[DataModelLast( {store.samples}, '(int32){n}' )]", True),
                     (f"And( {shown}, {store.holds(n, yes=False)} )", f"[{store.samples}]", True)]
        for visible, datamodel, aged in plots:
            out += ["te_history_plot = {", f'\tvisible = "[{visible}]"']
            out += [f"\t{ln}" for ln in _override("bar_size", [f"size = {{ {widths[v]} {dims.bar_h} }}"])]
            if pad[v] // 2:
                out += [f"\t{ln}" for ln in _override("plot_margin", [f"margin_right = {PLOT_MARGIN + pad[v] // 2}"])]
            out += [f"\t{ln}" for ln in _override("sample_datamodel", [f'datamodel = "{datamodel}"'])]
            if aged:
                out += [f"\t{ln}" for ln in _override(
                    "sample_visible", [f"visible = \"[LessThan_CFixedPoint( {store.age()}, '(CFixedPoint){n}' )]\""])]
            out.append("}")
    return out + range_notes(dims, rng, store)


def range_notes(dims: Dims, rng: Range, store: Store) -> list[str]:
    """A shorter range's line for a store whose newest sample is older than the
    range (a country no longer tracked, or a rule switched off): the plot draws
    no bar, and the chart's own empty state reads the store, which isn't empty.
    The longest range has none, since it draws whatever the store holds. The
    line sits in a holder shown with its range, so only the range on screen
    reads the store."""
    out = []
    for v, n in zip(rng.values[:-1], rng.samples[:-1]):
        stale = (f"GreaterThanOrEqualTo_CFixedPoint( Country.MakeScope.ScriptValue( '{store.idle}' ), "
                 f"'(CFixedPoint){n}' )")
        out += ["widget = {", f'\tvisible = "[{rng.shown(v)}]"', "\tsize = { 100% 100% }", "\talwaystransparent = yes",
                "\ttextbox = {", f'\t\tvisible = "[And( Not( IsDataModelEmpty( {store.samples} ) ), {stale} )]"',
                "\t\tparentanchor = center", "\t\tautoresize = yes", "\t\tmultiline = yes",
                f"\t\tmax_width = {dims.empty_w}", "\t\talign = hcenter|nobaseline", "\t\tusing = fontsize_medium",
                '\t\ttext = "te_hist_range_empty"', "\t}", "}"]
    return out


# The open button is two buttons in one slot (spec § 4.4), so no section needs
# to know which window it is in. Every chart host supplies a Country (PR F0):
# the player's, but in National Info (the Census Data window,
# PopBrowserPanel.GetCountry), which shows any country. For the player's own
# country (OWN_COUNTRY_ONLY) the button opens the player's viewer, in te_popups
# on te_popup, which reads GetPlayer; for another (OTHER_COUNTRY) it opens that
# country's viewer, which National Info instances at window level under its own
# Country, on te_ni_chart (NI_KEY, te_ni_chart_viewers). Outside National Info
# Country is always the player, so only the first ever shows there.
OWN_COUNTRY_ONLY = "[Country.IsLocalPlayer]"
OTHER_COUNTRY = "[Not( Country.IsLocalPlayer )]"
NI_KEY = "te_ni_chart"


def open_overrides(chart: Chart) -> list[str]:
    """What the panel's wrapper adds to its fragment (charts PR C2): the title
    narrowed beside the open button, and the slot's two buttons, which open
    the chart's viewer: the player's (te_popup) for the player's own country,
    another country's (te_ni_chart) for any other (F1.4)."""
    own = ["te_chart_open_button = {", f'\tvisible = "{OWN_COUNTRY_ONLY}"',
           f"\tonclick = \"[GetVariableSystem.Set('te_popup', '{popup_key(chart)}')]\"", "}"]
    other = ["te_chart_open_button = {", f'\tvisible = "{OTHER_COUNTRY}"',
             f"\tonclick = \"[GetVariableSystem.Set('{NI_KEY}', '{chart.id}')]\"", "}"]
    return (_override("chart_title_width", [f"max_width = {SMALL[chart.kind].title_w}"])
            + _override("chart_open", own + other))


def size_overrides(chart: Chart, size: Size, text: str) -> list[str]:
    """The blockoverrides the chart needs at the size beyond its fragment: its
    plots, where the fragment has no plot_layouts of its own (one with its own
    places them with ${plots}), each other the fragment doesn't carry whose
    value differs from te_history_chart's defaults (SMALL's monthly row, and
    TITLE_W), the chart's width among them, and at SMALL the open button
    beside the title."""
    dims, default = size[chart.kind], SMALL["monthly"]
    carried = set(re.findall(r'blockoverride "(\w+)"', text))
    out: list[str] = []
    if "plot_size" not in carried and dims.frame != default.frame:
        out += _override("plot_size", [f"size = {{ {dims.frame[0]} {dims.frame[1]} }}"])
    if "plot_layouts" not in carried:
        out += _override("plot_layouts", plot_layouts(dims, RANGES[chart.range], STORES[chart.store]))
    if "chart_text_width" not in carried and dims.text_w != default.text_w:
        out += _override("chart_text_width", [f"max_width = {dims.text_w}"])
    if "empty_width" not in carried and dims.empty_w != default.empty_w:
        out += _override("empty_width", [f"max_width = {dims.empty_w}"])
    if "chart_width" in carried:
        raise ValueError(f"{chart.id}: a fragment leaves chart_width to the generator")
    if dims.width != default.width:
        out += _override("chart_width", fixed_width(dims.width))
    if size is SMALL:
        if {"chart_title_width", "chart_open"} & carried:
            raise ValueError(f"{chart.id}: a fragment leaves chart_title_width and chart_open to the generator")
        out += open_overrides(chart)
    elif "chart_title_width" not in carried and dims.title_w != TITLE_W:
        out += _override("chart_title_width", [f"max_width = {dims.title_w}"])
    return out


# A world read's marker (spec 2026-11-02-charts-help-national-info § 6.7): the
# comment line over a read of the player's copy of what is the same for every
# country (the date), which test_te_system_tab_bodies.py's BindingTest lets
# through. The large wrapper keeps it, as the small one does.
WORLD = re.compile(r"^\s*# world: \S")


def render_chart(chart: Chart, size: Size) -> str:
    """The chart's te_history_chart instance at the size, dedented."""
    text = substitute(fragment(chart), chart, size)
    lines = text.split("\n")
    extra = size_overrides(chart, size, text)
    if extra:
        lines = lines[:-1] + [f"\t{ln}" for ln in extra] + lines[-1:]
    if size is not SMALL:
        lines = [ln for ln in lines if not ln.lstrip().startswith("#") or WORLD.match(ln)]
    return "\n".join(lines)


def wrapper(chart: Chart, size: Size) -> list[str]:
    """The chart in a column, as before the registry, at its fixed width (see
    THE WIDTH IS FIXED): never centred on a width its content gives it."""
    body = render_chart(chart, size).split("\n")
    head = ["direction = vertical", "parentanchor = hcenter"] + fixed_width(size[chart.kind].width)
    return ([f"type {wrapper_name(chart, size)} = flowcontainer {{"] + [f"\t{ln}" for ln in head] + [""]
            + [f"\t{ln}" if ln else "" for ln in body] + ["}"])


# --- the viewer (charts PR C2) ---------------------------------------------------
#
# Each chart's full-screen viewer (spec § 4.2) is a popup in te_popups
# (gui/te_popups.gui): te_chart_<id>_popup, deriving from the widget library's
# shell, te_ui_popup, shown on te_popup = chart_<id>, which the open button
# beside the panel chart's title sets. All of them sit in te_chart_popups, which
# the root instances once. Each holds its range buttons, the large chart and the
# key its section draws, in that order.
#
# WHOSE CHART. The popup reads the player: a GetPlayer datacontext, the Country
# the Demographics charts read, carries the chart's scope-free gate (the tab's
# scripted GUI, on a parent of the entry's datacontext: gotcha #29), and under
# it a GetPlayerJournalEntry('<entry>') datacontext supplies the JournalEntry
# the other charts read. With the gate shut, the entry gone under an open
# viewer, one line says so (te_chart_gone), as the Space Race's popups do.
#
# THE GATE AND NOTHING ELSE. A panel also hides a chart, or its whole section,
# on conditions of its own, and the viewer leaves those out:
#   - Banking's section waits for the cycle to start (banking_dash_cycle_running)
#     and the Nuclear Taboo's for the world's first warhead
#     (nd_taboo_exists_sgui); the Strategic Reserve's row for its good's unlock
#     (st_res_adjust_<good>_sgui); Demographics' tab for the first census
#     (te_pops_demog_tab_unlock_sgui's is_valid). Each only ever turns on, and
#     the open button lives on the chart, so no viewer opens before it does.
#   - Chart.shown, a chart's own visible (four Banking charts): inflation's and
#     the exchange rate's are a game rule, fixed for the game; the two policy-
#     rate charts take turns on the Digital Currency law. A law that changes
#     under an open viewer leaves its chart drawing, on the axis it was opened
#     with, until the player opens the other from the panel.
# test_te_popups.py's ChartPopupTest holds every popup to its gate alone.

# The key under the large chart: the type the section itself shows under its
# range buttons, so the two never drift (by system), with the height the popup
# allows it.
KEYS = {
    "banking": ("te_banking_hist_marker_key", 88),          # four lines of fontsize_medium: the
                                                            # marker's, wrapped to two, and the crash's,
                                                            # one in English, two in German
    "demographics": ("te_demog_hist_pip_legend", 26),       # one line
    "cultural_hegemony": ("te_ch_hist_model_key", 184),     # eight rows of ch_fontsize_row (17)
}

# The popup's header: the chart's own title, but for the Strategic Reserve's,
# whose "Fill by Month" sits in its good's row on the panel; the viewer's header
# names the good ("Strategic Reserve: Grain").
POPUP_TITLES = {f"st_res_{g}": f"te_chart_st_res_{g}_title" for g in ST_RES_GOODS}

# The popup's size (te_ui_popup's popup_size): the large frame plus the shell's
# frame around it, and every row's height, so no chart scrolls.
POPUP_MARGIN_W = 2 * 35 + 2 * 10 + 8     # Window_Margins' sides, the list's margin, a vertical
                                         # scrollbar (NGUI SCROLLBAR_WIDTH)
POPUP_MARGIN_H = 56 + 18 + 20 + 2 * 6    # header_pattern, Window_Margins' top and bottom, the list's margin
RANGE_ROW_H = 26 + 2 * 4                 # a te_history_range_button, the row's margin
CHART_TEXT_H = 2 * 4 + 28 + 2 * 18 + 2 * 2   # the chart's margin, its title, two legend lines, their spacing
POPUP_SPACING = 4                        # between the popup's rows
SCREEN = (1920, 1080)                   # the smallest screen it is for, at UI scale 1: 1600 x 900 until the owner's
                                        # 2026-12-08 "we can fairly size for at least 1920x1080" (spec § 4.2 had 1600 x 900)
RANGE_BUTTON_W = 72                      # te_history_range_button's own width


def popup_name(chart: Chart) -> str:
    return f"te_chart_{chart.id}_popup"


def range_row_name(var: str) -> str:
    return f"te_chart_range_row_{var}"


def popup_title(chart: Chart) -> str:
    """The popup header's loc key: the chart's title, or POPUP_TITLES'."""
    if chart.id in POPUP_TITLES:
        return POPUP_TITLES[chart.id]
    m = re.search(r'blockoverride "chart_title" \{\s*text = "(\w+)"', fragment(chart))
    if not m:
        raise ValueError(f"{chart.id}: no chart_title in its fragment")
    return m.group(1)


def _up(n: int, step: int) -> int:
    return -(-n // step) * step


def popup_size(chart: Chart) -> tuple[int, int]:
    """The popup's width and height: the large frame and the rows around it,
    rounded up to 10 and 20 px."""
    frame = LARGE[chart.kind].frame
    key = KEYS.get(chart.system)
    height = (POPUP_MARGIN_H + RANGE_ROW_H + POPUP_SPACING + CHART_TEXT_H + frame[1]
              + (POPUP_SPACING + key[1] if key else 0))
    return _up(frame[0] + POPUP_MARGIN_W, 10), _up(height, 20)


def gate_test(chart: Chart) -> str:
    """The chart's scope-free gate: its tab's scripted GUI on the player."""
    return f"GetScriptedGui('{chart.gate}').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"


def _has(var: str, value: str) -> str:
    return f"GetVariableSystem.HasValue( '{var}', '{value}' )"


def _pressed(rng: Range, value: str) -> str:
    """A range button's down: drawn pressed while its range is shown
    (Range.shown), the default's while no other value is set."""
    others = [v for v in rng.values if v != rng.default]
    if value == rng.default:
        return f"Not( Or( {_has(rng.var, others[0])}, {_has(rng.var, others[1])} ) )"
    return _has(rng.var, value)


def range_row(rng: Range) -> list[str]:
    """The three range buttons the sections draw for the variable, so the
    viewer and the panel share one range: each drawn pressed while its range is
    shown (Range.default's while no value is set)."""
    pressed = {v: _pressed(rng, v) for v in rng.values}
    out = [f"type {range_row_name(rng.var)} = flowcontainer {{", "\tdirection = horizontal", "\tignoreinvisible = yes",
           "\tparentanchor = hcenter", "\tspacing = 4", "\tmargin = { 4 4 }"]
    for value, label in zip(rng.values, rng.labels):
        out += ["", "\tte_history_range_button = {"]
        if rng.button_w != RANGE_BUTTON_W:
            out.append(f"\t\tsize = {{ {rng.button_w} 26 }}")
        out += [f"\t\t{ln}" for ln in _override("range_text", [f'text = "{label}"'])]
        out += [f"\t\t{ln}" for ln in _override("range_enabled", [f'down = "[{pressed[value]}]"'])]
        out += [f"\t\t{ln}" for ln in _override("range_onclick",
                                                 [f"onclick = \"[GetVariableSystem.Set( '{rng.var}', '{value}' )]\""])]
        out.append("\t}")
    return out + ["}"]


def _container(lines: list[str], head: list[str]) -> list[str]:
    return (["flowcontainer = {"] + [f"\t{ln}" for ln in head]
            + ["\tdirection = vertical", "\tignoreinvisible = yes", "\tspacing = 4", ""]
            + [f"\t{ln}" if ln else "" for ln in lines] + ["}"])


def popup(chart: Chart) -> list[str]:
    """te_chart_<id>_popup: the chart alone, at the viewer's size."""
    width, height = popup_size(chart)
    content = [f"{range_row_name(chart.range)} = {{}}", f"{wrapper_name(chart, LARGE)} = {{}}"]
    if chart.system in KEYS:
        content.append(f"{KEYS[chart.system][0]} = {{}}")
    if chart.entry is not None:
        content = _container(content, [f"datacontext = \"[GetPlayerJournalEntry('{chart.entry}')]\""])
    shown = _container(content, ['datacontext = "[GetPlayer]"', f'visible = "[{gate_test(chart)}]"'])
    gone = ["textbox = {", f'\tvisible = "[Not( {gate_test(chart)} )]"', "\tparentanchor = hcenter",
            "\tautoresize = yes", "\tmultiline = yes", f"\tmax_width = {LARGE[chart.kind].text_w}",
            "\talign = hcenter|nobaseline", "\tusing = fontsize_large", '\ttext = "te_chart_gone"', "}"]
    out = [f"type {popup_name(chart)} = te_ui_popup {{"]
    out += [f"\t{ln}" for ln in _override(
        "popup_visible", [f"visible = \"[GetVariableSystem.HasValue('te_popup', '{popup_key(chart)}')]\""])]
    out += [f"\t{ln}" for ln in _override("popup_title", [f'text = "{popup_title(chart)}"'])]
    out += [f"\t{ln}" for ln in _override("popup_size", [f"size = {{ {width} {height} }}"])]
    out += [f"\t{ln}" if ln else "" for ln in _override("popup_list", shown + gone)]
    return out + ["}"]


def popups() -> list[str]:
    """te_chart_popups: every chart's popup, for te_popups to instance once."""
    return (["type te_chart_popups = widget {", "\tsize = { 100% 100% }", ""]
            + [f"\t{popup_name(c)} = {{}}" for c in CHARTS] + ["}"])


# --- another country's viewer (National Info, plan PR F1.4) ------------------------
#
# National Info (the Census Data window, gui/pop_browser_panel.gui) shows any
# country, and te_popups reads the player, so another country's chart opens in
# a viewer the window instances itself, at window level, outside its scroll
# area: te_ni_chart_<id>_popup, shown on te_ni_chart = <id>, which the open
# slot's second button sets. Its datacontext is the window's own Country, so it
# has no GetPlayer and no entry: the same range buttons, large chart and key as
# the player's viewer, without the gate (the button lives on a chart the panel
# draws only while its tab is open for that country). Its close buttons clear
# te_ni_chart (te_ui_popup's popup_close), and the window's _show state clears
# it too, so a viewer left open never reopens with the window. One a chart, for
# every chart, so a system joins National Info with no change here.

def ni_popup_name(chart: Chart) -> str:
    return f"te_ni_chart_{chart.id}_popup"


def ni_popup(chart: Chart) -> list[str]:
    """te_ni_chart_<id>_popup: the chart alone at the viewer's size, for the
    country National Info shows."""
    width, height = popup_size(chart)
    content = [f"{range_row_name(chart.range)} = {{}}", f"{wrapper_name(chart, LARGE)} = {{}}"]
    if chart.system in KEYS:
        content.append(f"{KEYS[chart.system][0]} = {{}}")
    out = [f"type {ni_popup_name(chart)} = te_ui_popup {{"]
    out += [f"\t{ln}" for ln in _override(
        "popup_visible", [f"visible = \"[GetVariableSystem.HasValue('{NI_KEY}', '{chart.id}')]\""])]
    out += [f"\t{ln}" for ln in _override("popup_close", [f"onclick = \"[GetVariableSystem.Clear('{NI_KEY}')]\""])]
    out += [f"\t{ln}" for ln in _override("popup_title", [f'text = "{popup_title(chart)}"'])]
    out += [f"\t{ln}" for ln in _override("popup_size", [f"size = {{ {width} {height} }}"])]
    out += [f"\t{ln}" if ln else "" for ln in _override("popup_list", _container(content, []))]
    return out + ["}"]


def ni_popups() -> list[str]:
    """te_ni_chart_viewers: every chart's viewer for another country, for
    National Info to instance once. Up only while one is open, as te_popups is
    only while te_popup exists: no full-window widget lies over the Pops rows,
    and the 34 viewers are built only then."""
    return (["type te_ni_chart_viewers = widget {", "\tsize = { 100% 100% }",
             f"\tvisible = \"[GetVariableSystem.Exists('{NI_KEY}')]\"", ""]
            + [f"\t{ni_popup_name(c)} = {{}}" for c in CHARTS] + ["}"])


# --- the file -------------------------------------------------------------------

HEADER = [
    "### AUTO-GENERATED by scripts/generators/gen_te_history_charts.py from its CHARTS registry",
    "### and the fragments in scripts/generators/te_history_charts/. Do not edit.",
    "### Each history chart as two wrapper types: te_hist_<id>, the panel's size, which the",
    "### chart's section instances where the chart sits, and te_hist_<id>_large, the",
    "### full-screen viewer's. Each is a plain flowcontainer holding the chart's",
    "### te_history_chart instance inline (gotcha #37). The large one leaves out the chart's",
    "### comments, which describe the panel's size. How to add a chart: the generator's",
    "### docstring and docs/systems/mod_systems/history_charts.md.",
    "### Then the viewer (charts PR C2): each range variable's buttons (te_chart_range_row_<var>),",
    "### each chart's popup (te_chart_<id>_popup, on te_popup = chart_<id>) and te_chart_popups,",
    "### which gui/te_popups.gui instances. Then another country's viewer (National Info, PR F1):",
    "### each chart's popup (te_ni_chart_<id>_popup, on te_ni_chart = <id>) and te_ni_chart_viewers,",
    "### which gui/pop_browser_panel.gui instances.",
    "",
]


def _validate() -> None:
    if len(BY_ID) != len(CHARTS):
        raise ValueError("chart ids are unique")
    used: dict[str, set[str]] = {s: set() for s in SYSTEMS}
    for c in CHARTS:
        if c.kind not in KINDS:
            raise ValueError(f"{c.id}: kind {c.kind!r} isn't one of {KINDS}")
        if c.range not in RANGES:
            raise ValueError(f"{c.id}: range {c.range!r} isn't in RANGES")
        if (c.kind == "monthly") != (c.range == "te_hist_range"):
            raise ValueError(f"{c.id}: a monthly chart reads te_hist_range, an annual one its own range")
        if c.fragment not in fragments(c.system):
            raise ValueError(f"{c.id}: no fragment {c.fragment} in {c.system}.gui.in")
        if c.store not in STORES:
            raise ValueError(f"{c.id}: store {c.store!r} isn't in STORES")
        text = fragment(c)
        if re.search(r'blockoverride "(sample_datamodel|sample_visible)"|\bte_history_plot = \{', text):
            raise ValueError(f"{c.id}: a fragment leaves its plots to the generator (${{plots}})")
        carries = 'blockoverride "plot_layouts"' in text
        if len(PLOTS_LINE.findall(text)) != (1 if carries else 0):
            raise ValueError(f"{c.id}: a fragment's own plot_layouts places its plots with one ${{plots}} line")
        used[c.system].add(c.fragment)
    for rng in RANGES.values():
        if rng.default not in rng.values:
            raise ValueError(f"{rng.var}: default {rng.default!r} isn't one of {rng.values}")
    for s in SYSTEMS:
        unused = set(fragments(s)) - used[s]
        if unused:
            raise ValueError(f"{s}.gui.in: fragments no chart uses: {sorted(unused)}")
    for size in SIZES:
        for kind, dims in size.kinds.items():
            title_row = dims.title_w + (OPEN_GAP + OPEN_BUTTON if size is SMALL else 0)
            if TEXT_MARGIN + max(title_row, dims.text_w) > dims.width or dims.empty_w > dims.frame[0]:
                raise ValueError(f"{size.name} {kind}: the text is wider than the chart's {dims.width} px")
    if set(KEYS) - set(SYSTEMS) or set(POPUP_TITLES) - set(BY_ID):
        raise ValueError("KEYS names a system, and POPUP_TITLES a chart, that CHARTS doesn't")
    for c in CHARTS:
        width, height = popup_size(c)
        if width > SCREEN[0] or height > SCREEN[1]:
            raise ValueError(f"{c.id}: a {width} x {height} popup doesn't fit a {SCREEN[0]} x {SCREEN[1]} screen")


def render() -> str:
    _validate()
    lines = list(HEADER) + ["types te_history_charts_generated_types", "{"]
    for i, chart in enumerate(CHARTS):
        for size in SIZES:
            if i or size is not SMALL:
                lines.append("")
            if size is SMALL:
                lines.append(f"\t### {chart.id}: {chart.system}, {chart.kind}")
            lines += [f"\t{ln}" if ln else "" for ln in wrapper(chart, size)]
    lines += ["", "\t### The viewer: the range buttons, a range variable a row"]
    for i, rng in enumerate(RANGES.values()):
        if i:
            lines.append("")
        lines += [f"\t{ln}" if ln else "" for ln in range_row(rng)]
    lines += ["", "\t### The viewer: each chart's popup"]
    for i, chart in enumerate(CHARTS):
        if i:
            lines.append("")
        lines += [f"\t{ln}" if ln else "" for ln in popup(chart)]
    lines += ["", "\t### The viewer: every popup, for te_popups (gui/te_popups.gui)"]
    lines += [f"\t{ln}" if ln else "" for ln in popups()]
    lines += ["", "\t### Another country's viewer (National Info): each chart's popup"]
    for i, chart in enumerate(CHARTS):
        if i:
            lines.append("")
        lines += [f"\t{ln}" if ln else "" for ln in ni_popup(chart)]
    lines += ["", "\t### Another country's viewer: every popup, for National Info (gui/pop_browser_panel.gui)"]
    lines += [f"\t{ln}" if ln else "" for ln in ni_popups()]
    lines.append("}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    data = BOM + render().encode("utf-8")
    if "--check" in argv:
        if not GUI_OUT.exists() or GUI_OUT.read_bytes() != data:
            print(f"stale: {GUI_OUT} (run python3 scripts/generators/gen_te_history_charts.py)")
            return 1
        return 0
    GUI_OUT.write_bytes(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
