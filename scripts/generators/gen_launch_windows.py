"""Generate Solar System Colonization's launch windows (Global Commons § 5.3).

Chemical rockets reach the planets on minimum-energy (Hohmann) transfers, which
open once per synodic period. This works out, from Keplerian mean elements, the
departure dates of those transfers from 1900 to the game's END_DATE, and writes
them as month-index ranges against ``te_history_month_index``
(common/script_values/te_history_values.txt):

* common/scripted_triggers/sr_launch_windows_generated.txt:
  ``sr_window_open_<body>`` -- the body's window is open this month.
* common/script_values/sr_launch_windows_generated.txt:
  ``sr_window_months_to_next_<body>`` (0 while open), ``sr_launch_offset_<body>``
  (signed months from the nearest optimum), ``sr_launch_premium_<body>``
  (the off-window premium for that offset, as a fraction: 0.35 = +35%) and
  ``sr_launch_premium_ntp_<body>`` (the same with Nuclear Thermal Propulsion),
  with the readers of the month's cache.
* docs/engine/launch_windows_report.md -- every window body's cycle, its
  premium curves (chemical and nuclear thermal) with the spread across
  cycles, the historical launches the
  method is checked against, the Mars windows of era 11, the transit
  times, and the fleets' legs.
* common/script_values/sr_fleet_legs_generated.txt -- the legs between the
  eighteen fleet locations (solar colonization slice 6 design § 1.2,
  docs/superpowers/archive/specs/2026-10-26-solar-colonization-fleets-design.md): for
  every ordered pair and drive, ``sr_leg_quarters_<drive>_<a>_<b>`` (quarter-months,
  the fleets' clock: docs/superpowers/specs/2026-11-25-space-fleet-clock-and-battles-design.md
  § 1.3) and ``sr_leg_dv_<drive>_<a>_<b>`` (km/s), and the same for a fleet of
  rapid response hulls alone at RAPID_DV_FACTOR times its drive's delta-V
  (``sr_leg_*_rapid_<drive>_<a>_<b>``, ``sr_fl_rapid_dv_factor``).

Transit times (solar colonization slices 2-3 design § 2,
docs/superpowers/specs/2026-10-25-solar-colonization-population-and-transit-design.md):
for every window body, Mercury and the Moon, the months a colony fleet takes by each of
four drives (``DRIVES``), as ``sr_transit_<drive>_<body>`` by the same signed
months from the optimum as the premium. Chemical is the body's median Hohmann
time; fusion the shortest Lambert transfer within its delta-v budget; the
torch and antimatter drives a brachistochrone at their acceleration, capped by
their delta-v. Mercury, never gated, has one figure per drive; the Moon, never
gated either, a constant 0 (lunar colonization design § 3.3).

The rule (spec § 5.3): a departure date *d* is optimal when the target's true
longitude at *d + T* equals Earth's at *d* + 180 degrees, where *T* is half the
period of the transfer ellipse from Earth's radius at *d* to the target's at
arrival. *T* is the earliest time that agrees with itself (the target's radius
at *d + T* gives back *T*), sought from the Hohmann time to the target's
distance at departure (``arrival_hohmann_days``); where none is near, as for
Sedna receding from 1997, that seed stands. The window is the optimum's
calendar month and the months either side.

The premium (spec § 5.2a) is the propellant an off-window transfer needs: for
each departure, a Lambert solver finds the least delta-v over all transfer
times (departure from a 200 km parking orbit, capture into a loose orbit at the
target, or rendezvous with a small body); the premium is the rocket equation's
extra mass, ``exp(extra delta-v / 3.7 km/s) - 1``, at a methane-oxygen engine's
exhaust velocity. A month's figure is its best departure day. The extra
delta-v is taken against the cycle's best window month, averaged over a sample
of cycles spread across the whole span, and stored up to +100,000%. Window
months are free whatever the curve says. A nuclear thermal engine (Nuclear
Thermal Propulsion; lunar colonization design § 9,
docs/superpowers/specs/2026-10-29-lunar-colonization-design.md) flies the same
transfers at about 9 km/s, so its premium is ``exp(extra delta-v / 9 km/s) - 1``,
which is ``(1 + p)^(3.7 / 9) - 1`` for the chemical premium p: a second curve,
which a country with the technology pays (``sr_window_premium_country_<body>``).

Sources:
* Planets: E. M. Standish, "Keplerian Elements for Approximate Positions of the
  Major Planets", JPL Solar System Dynamics, Table 1 (mean ecliptic and equinox
  of J2000, valid 1800-2050; https://ssd.jpl.nasa.gov/planets/approx_pos.html).
  Earth is the Earth-Moon barycentre. Past 2050 the linear rates extrapolate,
  which is well inside a month's precision by 2136.
* Asteroids and the Kuiper Belt: JPL Small-Body Database osculating elements
  (heliocentric, ecliptic J2000), propagated two-body. Epoch JD 2460600.5
  (2024-10-17.0 TDB) for Ceres, Vesta, Psyche, Pallas and Hygiea; JD 2457588.5
  (2016-07-19.0 TDB) for Pluto. Read 2026-10-16 through Wolfram|Alpha's
  MinorPlanet data, which serves the SBDB's elements (ssd.jpl.nasa.gov was not
  reachable from the session that wrote this). Eris, Makemake, Haumea and
  Sedna: epoch JD 2461200.5 (2026-06-09.0 TDB), read 2026-12-05 from the SBDB
  API (https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=<name>&full-prec=1), which
  also served Pluto's row above unchanged.

Run ``python3 scripts/generators/gen_launch_windows.py [--dry-run | --check]``.
No game install, mod state or running server is needed; full server reloads
call ``regenerate``. Needs numpy (requirements.txt).
"""

from __future__ import annotations

import argparse
import math
import re
from dataclasses import dataclass, field
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]

TRIGGERS_OUT = Path("common/scripted_triggers/sr_launch_windows_generated.txt")
VALUES_OUT = Path("common/script_values/sr_launch_windows_generated.txt")
LEGS_OUT = Path("common/script_values/sr_fleet_legs_generated.txt")
REPORT_OUT = Path("docs/engine/launch_windows_report.md")
DEFINES = Path("common/defines/extra_defines.txt")

START_YEAR = 1900
HEADER = "# AUTO-GENERATED by scripts/generators/gen_launch_windows.py - do not edit manually.\n"

# ---------------------------------------------------------------------------
# Constants (AU, days, radians unless named otherwise)
# ---------------------------------------------------------------------------
AU_KM = 149_597_870.7
DAY_S = 86_400.0
AU_PER_DAY_KMS = AU_KM / DAY_S  # 1 AU/day in km/s
GAUSS_K = 0.01720209895  # Gaussian gravitational constant, rad/day
MU_SUN = GAUSS_K * GAUSS_K  # AU^3/day^2
J2000 = 2451545.0
DEG = math.pi / 180.0

EXHAUST_VELOCITY_KMS = 3.7  # methane-oxygen, spec § 5.2a
NTP_EXHAUST_VELOCITY_KMS = 9.0  # nuclear thermal (Isp about 900 s), lunar colonization design § 9
PREMIUM_CAP = 1000.0  # +100,000%: the script's number range, spec § 5.2a
MU_EARTH = 398_600.4418  # km^3/s^2
R_PARKING = 6_378.137 + 200.0  # km: 200 km circular parking orbit
CAPTURE_ECCENTRICITY = 0.9  # a loose capture orbit at the target

# Standish Table 1 (1800-2050): a [AU], e, I, L, long. peri, long. node [deg],
# then the same six rates per Julian century.
STANDISH = {
    "mercury": ((0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593),
                (0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081)),
    "earth": ((1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0),
              (0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0)),
    "venus": ((0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255),
              (0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418)),
    "mars": ((1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891),
             (0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343)),
    "jupiter": ((5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909),
                (-0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106)),
    "saturn": ((9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448),
               (-0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794)),
    "uranus": ((19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503),
               (-0.00196176, -0.00004397, -0.00242939, 428.48202785, 0.40805281, 0.04240589)),
    "neptune": ((30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574),
                (0.00026291, 0.00005105, 0.00035372, 218.45945325, -0.32241464, -0.00508664)),
}

# JPL SBDB osculating elements: epoch JD, a [AU], e, i, node, arg. peri, mean
# anomaly [deg]. a converted from the metres Wolfram|Alpha serves (/1 AU).
SBDB = {
    "ceres": (2460600.5, 2.766620, 0.07918392, 10.58790273, 80.25413636, 73.28579703, 145.84904178),
    "vesta": (2460600.5, 2.360925, 0.09000112, 7.14398497, 103.70469149, 151.67635820, 278.02313961),
    "psyche": (2460600.5, 2.922468, 0.13412426, 3.09722930, 150.01901994, 229.58879023, 321.86558310),
    "pallas": (2460600.5, 2.770344, 0.23043838, 34.92186070, 172.90614170, 310.89224122, 126.06757522),
    "hygiea": (2460600.5, 3.141326, 0.11044365, 3.83161865, 283.14846307, 312.62998141, 145.93643921),
    "pluto": (2457588.5, 39.588629, 0.25183788, 17.14771141, 110.29238405, 113.70900152, 38.68366347),
    "eris": (2461200.5, 67.933947, 0.43823853, 43.92582795, 36.00477044, 150.79492358, 211.77443428),
    "makemake": (2461200.5, 45.570933, 0.15888900, 29.02785604, 79.29483382, 297.09227334, 169.93799620),
    "haumea": (2461200.5, 43.060290, 0.19444301, 28.20847393, 121.78605613, 240.69054725, 223.21041188),
    "sedna": (2461200.5, 543.719529, 0.85988246, 11.92527583, 144.50616627, 311.09877259, 358.59569440),
}

# Capture at the target: GM [km^3/s^2] and periapsis radius [km] of the loose
# capture orbit (a tenth of the radius up; at small bodies a rendezvous, GM 0).
CAPTURE = {
    "mercury": (22_031.86, 2_439.7 * 1.1),
    "venus": (324_858.592, 6_051.8 * 1.1),
    "mars": (42_828.37, 3_389.5 * 1.1),
    "jupiter": (126_686_534.0, 71_492.0 * 1.1),
    "saturn": (37_931_187.0, 60_268.0 * 1.1),
    "uranus": (5_793_939.0, 25_559.0 * 1.1),
    "neptune": (6_836_529.0, 24_764.0 * 1.1),
}


@dataclass(frozen=True)
class Body:
    key: str  # script token: sr_window_open_<key>
    name: str  # for the report
    stage: int  # colonization stage its sites belong to
    sites: tuple[str, ...]  # sr_colony_<site> global variables it gates


# Window bodies, in the order the panel lists them. Each colony site in
# sr_establish_colony_effect (common/scripted_effects/space_race_effects.txt)
# maps to one; the Moon, Mercury and the probes are not gated (spec § 5.2).
# The five stage-5 worlds, Sedna (an inner Oort cloud object) included, are a
# window body each on its own orbit (the owner, 2026-12-05: "it feels very odd
# that a fleet at Pluto can defend Makemake or whatever, when those worlds are
# much further than almost any pair of current locations"). Each has a synodic
# period within three days of a year, so each has a window a year; until then
# one body on Pluto's orbit stood for all five.
BODIES = (
    Body("mars", "Mars", 1, ("valles_marineris", "olympus_mons", "hellas_planitia",
                             "utopia_planitia", "arcadia_planitia")),
    Body("ceres", "Ceres", 1, ("ceres",)),
    Body("vesta", "Vesta", 1, ("vesta",)),
    Body("psyche", "Psyche", 1, ("psyche",)),
    Body("pallas", "Pallas", 1, ("pallas",)),
    Body("hygiea", "Hygiea", 1, ("hygiea",)),
    Body("jupiter", "Jupiter system", 2, ("io", "europa", "ganymede", "callisto", "himalia", "amalthea")),
    Body("venus", "Venus", 2, ("venus", "maat_mons", "maxwell_montes")),
    Body("saturn", "Saturn system", 3, ("titan", "enceladus", "rhea", "mimas", "iapetus", "kraken_mare")),
    Body("uranus", "Uranus system", 4, ("titania", "oberon", "miranda", "ariel")),
    Body("neptune", "Neptune system", 4, ("triton", "proteus")),
    Body("pluto", "Pluto", 5, ("pluto",)),
    Body("eris", "Eris", 5, ("eris",)),
    Body("makemake", "Makemake", 5, ("makemake",)),
    Body("haumea", "Haumea", 5, ("haumea",)),
    Body("sedna", "Sedna", 5, ("sedna",)),
)

# The debug lines' key to sr_window_body_code_<body>: a parameter can't be
# printed inside a debug_log string (scripting_best_practices.md, "No $PARAM$
# inside the string"), so the lines print the code and spell this out.
BODY_CODE_LEGEND = ", ".join(f"{i} {b.name}" for i, b in enumerate(BODIES, start=1))

# Cycles the premium curve is averaged over (evenly spread across the span),
# departure days sampled in each month, and the transfer-time search.
PREMIUM_CYCLES = 16
NEAR_DAYS = (1, 6, 11, 16, 21, 26)  # months within two of the optimum
FAR_DAYS = (1, 11, 21)  # the rest, where a few days hardly move the figure
TOF_GRID = 24
TOF_RANGE = (0.25, 2.6)  # times the body's Hohmann time
TOF_REFINE_STEPS = 10
LAMBERT_ITERATIONS = 32
# The Hohmann time to where a body is on arrival (arrival_hohmann_days): the
# earliest T with T = the Hohmann time to its distance at d + T, sought on a
# scan of this many points up to HOHMANN_BRACKET times the Hohmann time to its
# distance at departure (the seed), then bisected. A fixed-point iteration from
# the mean distance (four steps until 2026-12-05) swung either side of Eris's
# and ran out to Sedna's aphelion, 5,600 years on.
HOHMANN_BRACKET = 3.0
HOHMANN_SCAN = 24
HOHMANN_BISECT = 30


# The four drives of a colony fleet (slices 2-3 design § 1, § 2), slowest
# first. `budget_kms`: fusion's delta-v budget (departure plus capture, as the
# premium's), spent on the shortest Lambert transfer it covers. `accel_g` and
# `cap_kms`: a torch's constant acceleration and its delta-v cap, a
# brachistochrone that coasts at half the cap when the cap binds.
@dataclass(frozen=True)
class Drive:
    key: str  # script token: sr_transit_<key>_<body>
    name: str
    tech: str  # what gives it (report only; sr_drive_level in the script)
    budget_kms: float | None = None
    accel_g: float | None = None
    cap_kms: float | None = None


DRIVES = (
    Drive("chemical", "Chemical", "the Space Program"),
    Drive("fusion", "Fusion", "Fusion Power", budget_kms=30.0),
    Drive("torch", "Fusion torch", "Compact Fusion Reactors", accel_g=0.01, cap_kms=400.0),
    Drive("antimatter", "Antimatter", "Antimatter Production and an Antimatter Containment Facility",
          accel_g=0.03, cap_kms=2000.0),
)
# Rapid response (the owner, 2026-12-05: "these ships are supposed to represent
# building ships with a focus on speed, but the delta V gain from chemical to
# fusion is large. Maybe we should just have them always have ~50% more delta V
# than other ships at the same drive?"; and, having seen 1.5's trips: "This
# seems roughly right, but is a little slower than I was hoping. Could we do
# double the delta V? I am fine with no way home and with running out of supply
# and not catching the more advanced drive"). A fleet of rapid response hulls
# alone flies at its own drive with this many times that drive's delta-V: its
# propellant capacity (sr_fl_rapid_dv_factor, which gen_space_fleets writes
# from this into its sr_fleets_generated.txt for sr_fl_<n>_capacity_base), and
# what each leg may spend, on the fastest transfer that allows
# (rapid_leg_figures, the legs file's sr_leg_*_rapid_*). Change it here and
# re-run this generator and gen_space_fleets (a server reload runs both);
# nothing else holds the number.
RAPID_DV_FACTOR = 2.0
# The script value a fleet's chemical capacity is read from (the rapid chemical
# legs' ceiling: RAPID_DV_FACTOR x it, so every month whose cheapest transfer a
# full rapid response fleet carries is open to it).
FLEET_VALUES = Path("common/script_values/sr_fleet_values.txt")
# Bodies with no launch window (UNGATED_SITES) but a transit time: one figure
# per drive. Mercury's is its mean over evenly spread months of the span. The
# Moon's is a constant 0 on every drive (FIXED_TRANSIT): a crewed transfer
# takes about three days, so a fleet founds its world the month it leaves
# (lunar colonization design § 3.3). Its sites are gen_solar_sites' stage-0
# rows (test_launch_windows.py holds the two equal). It has no premium.
TRANSIT_ONLY = (
    Body("mercury", "Mercury", 3, ("mercury", "caloris", "rachmaninoff")),
    Body("moon", "The Moon", 0, ("shackleton", "peary", "tranquility", "marius_hills", "daedalus", "imbrium")),
)
FIXED_TRANSIT = {"moon": 0}  # body -> months on every drive
UNGATED_SITES = {site: b.stage for b in TRANSIT_ONLY for site in b.sites}  # site -> stage
TRANSIT_DAY = 15  # a fleet's departure day in its month
FUSION_TOF_RANGE = (0.05, 2.6)  # times the Hohmann time: fusion reaches far below chemical's grid
FUSION_TOF_GRID = 48
FUSION_REFINE_STEPS = 8
BRACHISTOCHRONE_ITERATIONS = 6
MERCURY_SAMPLES = 240
G0 = 9.80665  # m/s^2
MONTH_DAYS = 30.4375
# A fleet's legs are counted in quarter-months, the fleets' clock (the 1st, 8th,
# 15th and 22nd; design 2026-11-25 § 1.2, docs/superpowers/specs/
# 2026-11-25-space-fleet-clock-and-battles-design.md).
QUARTER_DAYS = MONTH_DAYS / 4


# ---------------------------------------------------------------------------
# Calendar
# ---------------------------------------------------------------------------
def jd_to_datetime(jd: float) -> datetime:
    return datetime(2000, 1, 1, 12) + timedelta(days=float(jd) - J2000)


def datetime_to_jd(dt: datetime) -> float:
    return J2000 + (dt - datetime(2000, 1, 1, 12)).total_seconds() / DAY_S


def month_index(year: int, month: int) -> int:
    """te_history_month_index: year * 12 + (0 = January ... 11 = December)."""
    return year * 12 + month - 1


def month_of(index: int) -> tuple[int, int]:
    return index // 12, index % 12 + 1


def month_label(index: int) -> str:
    year, month = month_of(index)
    return f"{year}.{month:02d}"


def jd_month_index(jd: float) -> int:
    dt = jd_to_datetime(jd)
    return month_index(dt.year, dt.month)


def end_date(root: Path = ROOT) -> tuple[int, int, int]:
    text = (root / DEFINES).read_text(encoding="utf-8-sig")
    match = re.search(r'END_DATE\s*=\s*"(\d+)\.(\d+)\.(\d+)"', text)
    if not match:
        raise ValueError(f"no END_DATE in {DEFINES}")
    return tuple(int(x) for x in match.groups())  # type: ignore[return-value]


def fleet_capacity(drive: str, root: Path = ROOT) -> float:
    """A fleet's propellant capacity on a drive, km/s, before tenders: the script's
    sr_fl_capacity_<drive> (sr_fleet_values.txt)."""
    text = (root / FLEET_VALUES).read_text(encoding="utf-8-sig")
    match = re.search(rf"(?m)^sr_fl_capacity_{drive} = \{{ value = ([\d.]+) \}}", text)
    if not match:
        raise ValueError(f"no sr_fl_capacity_{drive} in {FLEET_VALUES}")
    return float(match.group(1))


# ---------------------------------------------------------------------------
# Orbits
# ---------------------------------------------------------------------------
def _kepler(mean_anomaly: np.ndarray, e: np.ndarray | float) -> np.ndarray:
    m = np.remainder(mean_anomaly + np.pi, 2 * np.pi) - np.pi
    ecc = np.asarray(e, dtype=float)
    big_e = m + ecc * np.sin(m)
    for _ in range(30):
        delta = (big_e - ecc * np.sin(big_e) - m) / (1.0 - ecc * np.cos(big_e))
        big_e = big_e - delta
        if np.all(np.abs(delta) < 1e-13):
            break
    return big_e


def _elements(key: str, jd: np.ndarray):
    """(a, e, i, node, arg. peri, mean anomaly, mean motion) at each date."""
    jd = np.asarray(jd, dtype=float)
    if key in STANDISH:
        base, rate = STANDISH[key]
        t = (jd - J2000) / 36525.0
        a, e, inc, mean_long, peri_long, node = (b + r * t for b, r in zip(base, rate))
        inc, mean_long, peri_long, node = (x * DEG for x in (inc, mean_long, peri_long, node))
        mean_motion = (rate[3] - rate[4]) * DEG / 36525.0
        return a, e, inc, node, peri_long - node, mean_long - peri_long, mean_motion * np.ones_like(jd)
    epoch, a, e, inc, node, argp, m0 = SBDB[key]
    n = GAUSS_K / a ** 1.5
    ones = np.ones_like(jd)
    return (a * ones, e * ones, inc * DEG * ones, node * DEG * ones, argp * DEG * ones,
            m0 * DEG + n * (jd - epoch), n * ones)


def state(key: str, jd) -> tuple[np.ndarray, np.ndarray]:
    """Heliocentric ecliptic-J2000 position [AU] and velocity [AU/day]."""
    a, e, inc, node, argp, m, n = _elements(key, jd)
    big_e = _kepler(m, e)
    cos_e, sin_e = np.cos(big_e), np.sin(big_e)
    root = np.sqrt(1.0 - e * e)
    xp, yp = a * (cos_e - e), a * root * sin_e
    denom = 1.0 - e * cos_e
    vxp, vyp = -a * n * sin_e / denom, a * n * root * cos_e / denom
    co, so, cn, sn, ci, si = np.cos(argp), np.sin(argp), np.cos(node), np.sin(node), np.cos(inc), np.sin(inc)
    r11, r12 = co * cn - so * sn * ci, -so * cn - co * sn * ci
    r21, r22 = co * sn + so * cn * ci, -so * sn + co * cn * ci
    r31, r32 = so * si, co * si
    pos = np.stack([r11 * xp + r12 * yp, r21 * xp + r22 * yp, r31 * xp + r32 * yp], axis=-1)
    vel = np.stack([r11 * vxp + r12 * vyp, r21 * vxp + r22 * vyp, r31 * vxp + r32 * vyp], axis=-1)
    return pos, vel


def hohmann_time(r1, r2):
    return np.pi * np.sqrt(((r1 + r2) / 2.0) ** 3 / MU_SUN)


def arrival_hohmann_days(r_from: np.ndarray, key: str, d: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(days, found) per departure d: the Hohmann time from radius r_from to the body
    where it is on arrival, the earliest T = hohmann_time(r_from, |r(d + T)|). The seed
    is the Hohmann time to its distance at departure; a scan of HOHMANN_SCAN points up
    to HOHMANN_BRACKET seeds finds the first T past which the body is nearer than the
    transfer reaches, and bisection refines it. Where none is in the bracket the seed
    stands (`found` False): Sedna from 1997, receding faster than a slower transfer
    can chase it, meets a Hohmann transfer only near aphelion."""
    d = np.asarray(d, dtype=float)
    pos, _ = state(key, d)
    seed = hohmann_time(r_from, np.linalg.norm(pos, axis=-1))

    def gap(t: np.ndarray) -> np.ndarray:
        target, _ = state(key, d + t)
        return hohmann_time(r_from, np.linalg.norm(target, axis=-1)) - t
    lo = np.zeros_like(seed)
    hi = np.full_like(seed, np.nan)
    for j in range(1, HOHMANN_SCAN + 1):
        t = seed * (HOHMANN_BRACKET * j / HOHMANN_SCAN)
        open_ = np.isnan(hi)
        past = open_ & (gap(t) <= 0)
        hi = np.where(past, t, hi)
        lo = np.where(open_ & ~past, t, lo)
    found = ~np.isnan(hi)
    hi = np.where(found, hi, seed)
    lo = np.where(found, lo, seed)
    for _ in range(HOHMANN_BISECT):
        mid = 0.5 * (lo + hi)
        past = gap(mid) <= 0
        hi = np.where(found & past, mid, hi)
        lo = np.where(found & ~past, mid, lo)
    return np.where(found, 0.5 * (lo + hi), seed), found


def _phase(key: str, d: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(target longitude at arrival - Earth's at departure - 180 deg, wrapped to
    +-pi; the Hohmann transfer time) for departure dates d."""
    earth, _ = state("earth", d)
    tof, _ = arrival_hohmann_days(np.linalg.norm(earth, axis=-1), key, d)
    target, _ = state(key, d + tof)
    diff = np.arctan2(target[:, 1], target[:, 0]) - np.arctan2(earth[:, 1], earth[:, 0]) - np.pi
    return np.remainder(diff + np.pi, 2 * np.pi) - np.pi, tof


def hohmann_optima(key: str, jd_start: float, jd_end: float) -> list[tuple[float, float]]:
    """(departure JD, transfer time in days) of every optimum in the range: the
    zeros of _phase, bracketed on a 4-day grid and refined by bisection."""
    d = np.arange(math.floor(jd_start), math.ceil(jd_end) + 1, 4.0)
    f, _ = _phase(key, d)
    i = np.nonzero((np.sign(f[:-1]) != np.sign(f[1:])) & (np.abs(f[:-1]) < 1.5) & (np.abs(f[1:]) < 1.5))[0]
    lo, hi, f_lo = d[i], d[i + 1], f[i]
    for _ in range(16):  # 4 days / 2**16: a few seconds
        mid = 0.5 * (lo + hi)
        f_mid, _ = _phase(key, mid)
        same = np.sign(f_mid) == np.sign(f_lo)
        lo, f_lo = np.where(same, mid, lo), np.where(same, f_mid, f_lo)
        hi = np.where(same, hi, mid)
    roots = 0.5 * (lo + hi)
    _, tof = _phase(key, roots)
    return [(float(r), float(t)) for r, t in zip(roots, tof)]


# ---------------------------------------------------------------------------
# Lambert's problem (universal variables, zero revolutions, prograde)
# ---------------------------------------------------------------------------
def _stumpff(z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Stumpff functions C(z), S(z), with a series near zero."""
    c, s = np.empty_like(z), np.empty_like(z)
    near = np.abs(z) < 1e-6
    c[near], s[near] = 0.5 - z[near] / 24.0, 1.0 / 6.0 - z[near] / 120.0
    # Each side alone: cosh and sinh of every element, half of them thrown away, were a third of a run's time.
    side = (z > 0) & ~near
    x = z[side]
    root = np.sqrt(x)
    c[side], s[side] = (1.0 - np.cos(root)) / x, (root - np.sin(root)) / root ** 3
    side = (z <= 0) & ~near
    x = -z[side]
    root = np.sqrt(x)
    c[side], s[side] = (np.cosh(root) - 1.0) / x, (np.sinh(root) - root) / root ** 3
    return c, s


def lambert(r1: np.ndarray, r2: np.ndarray, tof: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Departure and arrival velocities [AU/day] for (N, 3) positions and N times."""
    n1 = np.linalg.norm(r1, axis=-1)
    n2 = np.linalg.norm(r2, axis=-1)
    cos_dnu = np.clip(np.sum(r1 * r2, axis=-1) / (n1 * n2), -1.0, 1.0)
    cross_z = r1[:, 0] * r2[:, 1] - r1[:, 1] * r2[:, 0]
    dnu = np.where(cross_z >= 0.0, np.arccos(cos_dnu), 2 * np.pi - np.arccos(cos_dnu))
    big_a = np.sin(dnu) * np.sqrt(n1 * n2 / np.maximum(1.0 - np.cos(dnu), 1e-14))
    sqrt_mu = math.sqrt(MU_SUN)
    lo = np.full_like(tof, -4.0 * np.pi ** 2)
    hi = np.full_like(tof, 4.0 * np.pi ** 2 - 1e-9)
    for _ in range(LAMBERT_ITERATIONS):
        z = 0.5 * (lo + hi)
        c, s = _stumpff(z)
        y = n1 + n2 + big_a * (z * s - 1.0) / np.sqrt(c)
        ok = y > 0.0
        chi = np.sqrt(np.where(ok, y, 0.0) / c)
        t = np.where(ok, (chi ** 3 * s + big_a * np.sqrt(np.where(ok, y, 0.0))) / sqrt_mu, -1.0)
        low = t < tof
        lo = np.where(low, z, lo)
        hi = np.where(low, hi, z)
    z = 0.5 * (lo + hi)
    c, s = _stumpff(z)
    y = np.maximum(n1 + n2 + big_a * (z * s - 1.0) / np.sqrt(c), 1e-12)
    f = 1.0 - y / n1
    g = big_a * np.sqrt(y / MU_SUN)
    gdot = 1.0 - y / n2
    v1 = (r2 - f[:, None] * r1) / g[:, None]
    v2 = (gdot[:, None] * r2 - r1) / g[:, None]
    return v1, v2


def _delta_v(key: str, v_inf_dep: np.ndarray, v_inf_arr: np.ndarray) -> np.ndarray:
    """Total delta-v [km/s] from hyperbolic excess speeds [km/s]."""
    v_circ = math.sqrt(MU_EARTH / R_PARKING)
    depart = np.sqrt(v_inf_dep ** 2 + 2 * MU_EARTH / R_PARKING) - v_circ
    if key in CAPTURE:
        mu, rp = CAPTURE[key]
        arrive = np.sqrt(v_inf_arr ** 2 + 2 * mu / rp) - math.sqrt(mu * (1 + CAPTURE_ECCENTRICITY) / rp)
    else:
        arrive = v_inf_arr  # rendezvous: no gravity worth the name
    return depart + arrive


def min_delta_v(key: str, departures: np.ndarray, hohmann_days: float) -> np.ndarray:
    """Least delta-v [km/s] over every transfer time, for each departure JD."""
    nd = departures.size
    earth_r, earth_v = state("earth", departures)
    grid = np.geomspace(TOF_RANGE[0], TOF_RANGE[1], TOF_GRID) * hohmann_days

    def cost(dep_index: np.ndarray, tof: np.ndarray) -> np.ndarray:
        r1, v_e = earth_r[dep_index], earth_v[dep_index]
        r2, v_t = state(key, departures[dep_index] + tof)
        v1, v2 = lambert(r1, r2, tof)
        dep = np.linalg.norm(v1 - v_e, axis=-1) * AU_PER_DAY_KMS
        arr = np.linalg.norm(v2 - v_t, axis=-1) * AU_PER_DAY_KMS
        return _delta_v(key, dep, arr)

    dep_index = np.repeat(np.arange(nd), TOF_GRID)
    tofs = np.tile(grid, nd)
    table = cost(dep_index, tofs).reshape(nd, TOF_GRID)
    best = np.argmin(table, axis=1)
    lo = grid[np.maximum(best - 1, 0)]
    hi = grid[np.minimum(best + 1, TOF_GRID - 1)]
    idx = np.arange(nd)
    golden = (math.sqrt(5) - 1) / 2
    x1 = hi - golden * (hi - lo)
    x2 = lo + golden * (hi - lo)
    f1, f2 = cost(idx, x1), cost(idx, x2)
    for _ in range(TOF_REFINE_STEPS):
        left = f1 < f2
        hi = np.where(left, x2, hi)
        lo = np.where(left, lo, x1)
        new_x = np.where(left, hi - golden * (hi - lo), lo + golden * (hi - lo))
        new_f = cost(idx, new_x)
        x2, f2, x1, f1 = (np.where(left, x1, new_x), np.where(left, f1, new_f),
                          np.where(left, new_x, x2), np.where(left, new_f, f2))
    return np.minimum(np.minimum(f1, f2), table.min(axis=1))


# ---------------------------------------------------------------------------
# Transit times (slices 2-3 design § 2)
# ---------------------------------------------------------------------------
def months_of(days: float) -> int:
    """Whole months, rounded half up, at least one: a colony fleet lands at a monthly step."""
    return max(1, int(math.floor(days / MONTH_DAYS + 0.5)))


def quarters_of(days: float) -> int:
    """Whole quarter-months, rounded half up, at least one: a fleet lands at a tick
    of the fleets' clock (four a month)."""
    return max(1, int(math.floor(days / QUARTER_DAYS + 0.5)))


def fusion_tof(key: str, departures: np.ndarray, hohmann_days: float, budget_kms: float) -> np.ndarray:
    """The shortest time of flight [days] whose delta-v is within the budget,
    per departure JD: the first grid time that is, refined by bisection
    against the one before it. The Hohmann time where none is."""
    nd = departures.size
    earth_r, earth_v = state("earth", departures)
    grid = np.geomspace(FUSION_TOF_RANGE[0], FUSION_TOF_RANGE[1], FUSION_TOF_GRID) * hohmann_days

    def cost(dep_index: np.ndarray, tof: np.ndarray) -> np.ndarray:
        r2, v_t = state(key, departures[dep_index] + tof)
        v1, v2 = lambert(earth_r[dep_index], r2, tof)
        dep = np.linalg.norm(v1 - earth_v[dep_index], axis=-1) * AU_PER_DAY_KMS
        arr = np.linalg.norm(v2 - v_t, axis=-1) * AU_PER_DAY_KMS
        return _delta_v(key, dep, arr)

    table = cost(np.repeat(np.arange(nd), FUSION_TOF_GRID), np.tile(grid, nd)).reshape(nd, FUSION_TOF_GRID)
    within = table <= budget_kms
    found = within.any(axis=1)
    first = np.argmax(within, axis=1)
    hi, lo = grid[first], grid[np.maximum(first - 1, 0)]
    refine = found & (first > 0)
    idx = np.arange(nd)
    for _ in range(FUSION_REFINE_STEPS):
        mid = 0.5 * (lo + hi)
        ok = cost(idx, mid) <= budget_kms
        hi = np.where(refine & ok, mid, hi)
        lo = np.where(refine & ~ok, mid, lo)
    return np.where(found, hi, hohmann_days)


def brachistochrone_days(key: str, departures: np.ndarray, accel_g: float, cap_kms: float) -> np.ndarray:
    """Days to the body at constant acceleration, turning at the midpoint, over
    the distance from Earth at departure to the body at arrival (iterated);
    with the delta-v cap binding, accelerate to half the cap, coast, brake."""
    accel = accel_g * G0
    v_max = cap_kms * 1000.0 / 2.0
    earth, _ = state("earth", departures)
    days = np.full(departures.shape, 30.0)
    for _ in range(BRACHISTOCHRONE_ITERATIONS):
        target, _ = state(key, departures + days)
        metres = np.linalg.norm(target - earth, axis=-1) * AU_KM * 1000.0
        full = 2.0 * np.sqrt(metres / accel)
        t_accel = v_max / accel
        capped = 2.0 * t_accel + (metres - accel * t_accel ** 2) / v_max
        days = np.where(accel * full / 2.0 > v_max, capped, full) / DAY_S
    return days


def drive_days(drive: Drive, key: str, departures: np.ndarray, hohmann_days: float) -> np.ndarray:
    if drive.budget_kms is not None:
        return fusion_tof(key, departures, hohmann_days, drive.budget_kms)
    if drive.accel_g is not None:
        return brachistochrone_days(key, departures, drive.accel_g, drive.cap_kms)
    return np.full(departures.shape, hohmann_days)


def transit_days(key: str, departures: np.ndarray, hohmann_days: float) -> dict[str, np.ndarray]:
    """{drive: days per departure}."""
    return {drive.key: drive_days(drive, key, departures, hohmann_days) for drive in DRIVES}


def tabulate(days: dict[str, np.ndarray], groups: np.ndarray, unit=months_of) -> dict[str, dict[int, int]]:
    """{drive: {group: whole units}}: each group's mean over its departures, in
    `unit` (months_of for colony fleets, quarters_of for fleets' legs), a better
    drive never slower than the one before it."""
    out: dict[str, dict[int, int]] = {}
    previous = None
    for drive in DRIVES:
        table = {}
        for g in sorted(set(groups.tolist())):
            n = unit(float(np.mean(days[drive.key][groups == g])))
            table[g] = n if previous is None else min(n, previous[g])
        out[drive.key] = table
        previous = table
    return out


def transit_months(key: str, departures: np.ndarray, groups: np.ndarray, hohmann_days: float) -> dict[str, dict[int, int]]:
    """{drive: {group: months}}: each group's mean over its departures, a
    better drive never slower than the one before it, chemical the Hohmann time."""
    return tabulate(transit_days(key, departures, hohmann_days), groups, months_of)


@dataclass
class TransitPlan:
    """A body with a transit time and no window (Mercury, the Moon): one figure per drive."""
    body: Body
    hohmann_days: float
    transit: dict[str, int]


def plan_transit_only(body: Body, first_month: int, last_month: int) -> TransitPlan:
    if body.key in FIXED_TRANSIT:
        return TransitPlan(body, 0.0, {d.key: FIXED_TRANSIT[body.key] for d in DRIVES})
    months = sorted({int(m) for m in np.linspace(first_month, last_month, MERCURY_SAMPLES).round()})
    departures = np.array([datetime_to_jd(datetime(*month_of(m), TRANSIT_DAY)) for m in months])
    earth, _ = state("earth", departures)
    tof, _ = arrival_hohmann_days(np.linalg.norm(earth, axis=-1), body.key, departures)
    hohmann_days = float(np.median(tof))
    table = transit_months(body.key, departures, np.zeros(departures.size, dtype=int), hohmann_days)
    return TransitPlan(body, hohmann_days, {drive: by_group[0] for drive, by_group in table.items()})


# ---------------------------------------------------------------------------
# Windows and premiums
# ---------------------------------------------------------------------------
@dataclass
class Window:
    optimum_jd: float
    transfer_days: float

    @property
    def optimum_month(self) -> int:
        return jd_month_index(self.optimum_jd)

    @property
    def start(self) -> int:
        return self.optimum_month - 1

    @property
    def end(self) -> int:
        return self.optimum_month + 1

    @property
    def arrival_month(self) -> int:
        return jd_month_index(self.optimum_jd + self.transfer_days)


@dataclass
class BodyPlan:
    body: Body
    windows: list[Window]
    half_span: int  # largest |offset| the offset chain can return
    extra_dv: dict[int, float] = field(default_factory=dict)  # mean extra km/s by offset
    premium: dict[int, float] = field(default_factory=dict)  # stored fraction by offset
    spread: dict[int, tuple[float, float]] = field(default_factory=dict)  # per-cycle premium range
    premium_ntp: dict[int, float] = field(default_factory=dict)  # the same at NTP_EXHAUST_VELOCITY_KMS
    spread_ntp: dict[int, tuple[float, float]] = field(default_factory=dict)
    best_dv: tuple[float, float] = (0.0, 0.0)  # cheapest window month: min, max over sampled cycles
    sampled: int = 0
    hohmann_days: float = 0.0  # median over its windows
    transit: dict[str, dict[int, int]] = field(default_factory=dict)  # drive -> offset -> months
    transit_quarters: dict[str, dict[int, int]] = field(default_factory=dict)  # the same in quarters (fleets' legs)
    chem_dv: dict[int, float] = field(default_factory=dict)  # a month's cheapest delta-v by offset, mean over cycles
    cycles: list[Window] = field(default_factory=list)  # the sampled cycles


def _round_premium(p: float) -> float:
    return min(PREMIUM_CAP, round(p * 100.0) / 100.0)


def premium_from_extra(extra_kms: float, exhaust_kms: float = EXHAUST_VELOCITY_KMS) -> float:
    """The rocket equation's extra propellant, as a fraction of the window's,
    for `extra_kms` more delta-v at an exhaust velocity of `exhaust_kms`."""
    return math.exp(max(0.0, extra_kms) / exhaust_kms) - 1.0


def _sample_cycles(windows: list[Window], first: int, last: int) -> list[Window]:
    inside = [w for w in windows if first <= w.optimum_month <= last]
    if len(inside) <= PREMIUM_CYCLES:
        return inside
    step = (len(inside) - 1) / (PREMIUM_CYCLES - 1)
    return [inside[round(i * step)] for i in range(PREMIUM_CYCLES)]


def plan_body(body: Body, first_month: int, last_month: int) -> BodyPlan:
    jd0 = datetime_to_jd(datetime(month_of(first_month)[0] - 2, 1, 1))
    jd1 = datetime_to_jd(datetime(month_of(last_month)[0] + 3, 1, 1))
    windows = [Window(d, t) for d, t in hohmann_optima(body.key, jd0, jd1)]
    # Keep the windows that matter from START_YEAR to END_DATE, plus one either
    # side so the offset and months-to-next chains are defined at both ends.
    keep = [i for i, w in enumerate(windows) if w.end >= first_month and w.start <= last_month]
    lo, hi = max(keep[0] - 1, 0), min(keep[-1] + 2, len(windows))
    windows = windows[lo:hi]
    gaps = [b.optimum_month - a.optimum_month for a, b in zip(windows, windows[1:])]
    half_span = max(math.ceil(g / 2) for g in gaps)
    plan = BodyPlan(body, windows, half_span)

    cycles = _sample_cycles(windows, first_month, last_month)
    plan.sampled = len(cycles)
    offsets = list(range(-half_span, half_span + 1))
    departures, owners = [], []
    for ci, w in enumerate(cycles):
        for off in offsets:
            year, month = month_of(w.optimum_month + off)
            for day in NEAR_DAYS if abs(off) <= 2 else FAR_DAYS:
                departures.append(datetime_to_jd(datetime(year, month, day)))
                owners.append((ci, off))
    hohmann_days = float(np.median([w.transfer_days for w in windows]))
    dv = min_delta_v(body.key, np.array(departures), hohmann_days)
    by_cycle: dict[int, dict[int, float]] = {}
    for (ci, off), value in zip(owners, dv):
        month_best = by_cycle.setdefault(ci, {})
        month_best[off] = min(month_best.get(off, math.inf), float(value))
    extras: dict[int, list[float]] = {off: [] for off in offsets}
    refs = []
    for months in by_cycle.values():
        ref = min(months[-1], months[0], months[1])
        refs.append(ref)
        for off in offsets:
            extras[off].append(months[off] - ref)
    plan.best_dv = (min(refs), max(refs))
    plan.chem_dv = {off: float(np.mean([months[off] for months in by_cycle.values()])) for off in offsets}
    plan.cycles = cycles
    for off in offsets:
        values = np.array(extras[off])
        plan.extra_dv[off] = float(np.mean(values))
        for exhaust, premium, spread in ((EXHAUST_VELOCITY_KMS, plan.premium, plan.spread),
                                         (NTP_EXHAUST_VELOCITY_KMS, plan.premium_ntp, plan.spread_ntp)):
            if -1 <= off <= 1:
                premium[off] = 0.0
            else:
                premium[off] = _round_premium(premium_from_extra(plan.extra_dv[off], exhaust))
            per_cycle = [min(PREMIUM_CAP, premium_from_extra(v, exhaust)) for v in values]
            spread[off] = (min(per_cycle), max(per_cycle))
    # Transit by drive, on the same offsets and cycles (one departure each, on
    # TRANSIT_DAY): what a fleet leaving that month takes.
    plan.hohmann_days = hohmann_days
    transit_deps, transit_groups = [], []
    for w in cycles:
        for off in offsets:
            transit_deps.append(datetime_to_jd(datetime(*month_of(w.optimum_month + off), TRANSIT_DAY)))
            transit_groups.append(off)
    days = transit_days(body.key, np.array(transit_deps), hohmann_days)
    plan.transit = tabulate(days, np.array(transit_groups), months_of)
    plan.transit_quarters = tabulate(days, np.array(transit_groups), quarters_of)
    return plan


# The computation depends only on the constants above and END_DATE, so a
# long-running server computes it once (about two seconds; the fleets' legs
# about fifteen more, _LEG_CACHE) and every later
# reload reuses it.
_PLAN_CACHE: dict[tuple[int, int], list[BodyPlan]] = {}
_TRANSIT_CACHE: dict[tuple[int, int], list[TransitPlan]] = {}


def plan_all(root: Path = ROOT) -> tuple[list[BodyPlan], int, int]:
    end_year, end_month, _ = end_date(root)
    first, last = month_index(START_YEAR, 1), month_index(end_year, end_month)
    if (first, last) not in _PLAN_CACHE:
        _PLAN_CACHE[first, last] = [plan_body(b, first, last) for b in BODIES]
    return _PLAN_CACHE[first, last], first, last


def plan_transit_all(root: Path = ROOT) -> list[TransitPlan]:
    _, first, last = plan_all(root)
    if (first, last) not in _TRANSIT_CACHE:
        _TRANSIT_CACHE[first, last] = [plan_transit_only(b, first, last) for b in TRANSIT_ONLY]
    return _TRANSIT_CACHE[first, last]


# ---------------------------------------------------------------------------
# The off-window launch rule (spec § 5.2a), for the report and the test
# ---------------------------------------------------------------------------
APPROACH_WEIGHT = {"standard": 1, "ambitious": 2}  # Safe never launches off-window


def months_to_free_window(offset: int, cycle: int) -> int:
    """m: months from `offset` (signed months from this cycle's optimum) to the
    first month of the next free window, in a cycle of `cycle` months."""
    if -1 <= offset <= 1:
        return 0
    if offset < -1:
        return -1 - offset
    return cycle - 1 - offset


def launch_offsets(premium: dict[int, float], pace: float, approach: str, goal: float = 400.0,
                   cycle: int = 26) -> list[int]:
    """Offsets of a `cycle`-month cycle in which a full bar launches: the window,
    and every other month whose premium passes goal x premium / pace <= k x m.
    An offset past half the cycle belongs to the next optimum, and a tie to
    the earlier one, as sr_launch_offset_<body> has it."""
    weight = APPROACH_WEIGHT[approach]
    months = list(range(-((cycle - 1) // 2), cycle // 2 + 1))
    out = []
    for off in months:
        p = premium.get(off, PREMIUM_CAP)
        m = months_to_free_window(off, cycle)
        if p == 0.0 or goal * p / pace <= weight * m:
            out.append(off)
    return out


def describe_launches(offsets: list[int]) -> str:
    """'in the window only' / '+2 to +3 after' style summary for the report."""
    after = [o for o in offsets if o > 1]
    before = [o for o in offsets if o < -1]
    parts = []
    if after:
        parts.append(f"{after[0]}–{after[-1]} months after" if len(after) > 1 else f"{after[0]} months after")
    if before:
        parts.append(f"{-before[-1]}–{-before[0]} months before" if len(before) > 1 else f"{-before[0]} months before")
    return "; ".join(parts) if parts else "in the window only"


# Historical launches the method is checked against (spec § 5.3): name, date.
HISTORY_MARS = (
    ("Mariner 4", "1964-11-28"),
    ("Mariner 9, Mars 2 and 3", "1971-05-30"),
    ("Viking 1 and 2", "1975-08-20"),
    ("Mars Global Surveyor, Pathfinder", "1996-11-07"),
    ("Spirit, Opportunity, Mars Express", "2003-06-10"),
    ("MRO", "2005-08-12"),
    ("Phoenix", "2007-08-04"),
    ("Curiosity", "2011-11-26"),
    ("MAVEN, Mangalyaan", "2013-11-05"),
    ("ExoMars TGO", "2016-03-14"),
    ("InSight", "2018-05-05"),
    ("Perseverance, Tianwen-1, Hope", "2020-07-30"),
)
HISTORY_VENUS = (
    ("Venera 7", "1970-08-17"),
    ("Venera 9", "1975-06-08"),
    ("Pioneer Venus Multiprobe", "1978-08-08"),
    ("Vega 1", "1984-12-15"),
    ("Venus Express", "2005-11-09"),
)
HISTORY_JUPITER = (
    ("Pioneer 10", "1972-03-03"),
    ("Pioneer 11", "1973-04-06"),
    ("Voyager 2", "1977-08-20"),
    ("Voyager 1", "1977-09-05"),
    ("Juno", "2011-08-05"),
)
HISTORY = {"mars": HISTORY_MARS, "venus": HISTORY_VENUS, "jupiter": HISTORY_JUPITER}


def history_rows(plan: BodyPlan) -> list[tuple[str, str, Window, float]]:
    """(mission, launch date, nearest window, days from its optimum)."""
    rows = []
    for name, date in HISTORY.get(plan.body.key, ()):
        jd = datetime_to_jd(datetime.strptime(date, "%Y-%m-%d"))
        window = min(plan.windows, key=lambda w: abs(w.optimum_jd - jd))
        rows.append((name, date, window, jd - window.optimum_jd))
    return rows


# ---------------------------------------------------------------------------
# Script output
# ---------------------------------------------------------------------------
def _num(x: float) -> str:
    text = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


GUARD_YEARS = 20  # the step chains' outer guard: one block per 20 years


def _guarded_blocks(entries: list[tuple[int, int, str]], first: int, last: int) -> list[str]:
    """Body lines of a step function of the month index, guarded by `year`.

    `entries` are (threshold, value, comment): the value holds for every month
    up to and including its threshold, after the previous entry's. Each block
    of GUARD_YEARS lists only the entries its months can reach, its last as
    `else`, so a lookup reads `year` a few times and the month index only for
    the block's own windows."""
    lines = []
    first_year, last_year = month_of(first)[0], month_of(last)[0]
    decades = list(range(first_year - first_year % GUARD_YEARS, last_year + 1, GUARD_YEARS))
    for di, year in enumerate(decades):
        lo = month_index(year, 1) if di else -10 ** 9
        hi = month_index(year + GUARD_YEARS - 1, 12) if di < len(decades) - 1 else 10 ** 9
        start = next(i for i, e in enumerate(entries) if e[0] >= lo)
        stop = next((i for i, e in enumerate(entries) if e[0] >= hi), len(entries) - 1)
        chosen = entries[start:stop + 1]
        if di == 0:
            lines.append(f"\tif = {{\n\t\tlimit = {{ year < {year + GUARD_YEARS} }}")
        elif di < len(decades) - 1:
            lines.append(f"\telse_if = {{\n\t\tlimit = {{ year < {year + GUARD_YEARS} }}")
        else:
            lines.append("\telse = {")
        for ci, (threshold, value, comment) in enumerate(chosen):
            note = f" # {comment}" if comment else ""
            if len(chosen) == 1:
                lines.append(f"\t\tvalue = {value}{note}")
            elif ci == 0:
                lines.append(f"\t\tif = {{ limit = {{ te_history_month_index <= {threshold} }} value = {value} }}{note}")
            elif ci < len(chosen) - 1:
                lines.append(f"\t\telse_if = {{ limit = {{ te_history_month_index <= {threshold} }} value = {value} }}{note}")
            else:
                lines.append(f"\t\telse = {{ value = {value} }}{note}")
        lines.append("\t}")
    return lines


def _offset_tree(key: str, table: dict[int, float], offsets: list[int], depth: int) -> list[str]:
    """A binary search on sr_launch_offset_<key> returning table[offset]."""
    tab = "\t" * depth
    if len(offsets) == 1:
        return [f"{tab}value = {_num(table[offsets[0]])} # offset {offsets[0]:+d}"]
    if all(table[o] == table[offsets[0]] for o in offsets):
        return [f"{tab}value = {_num(table[offsets[0]])} # offsets {offsets[0]:+d} to {offsets[-1]:+d}"]
    mid = len(offsets) // 2
    left, right = offsets[:mid], offsets[mid:]
    lines = [f"{tab}if = {{", f"{tab}\tlimit = {{ sr_launch_offset_{key} < {right[0]} }}"]
    lines += _offset_tree(key, table, left, depth + 1)
    lines += [f"{tab}}}", f"{tab}else = {{"]
    lines += _offset_tree(key, table, right, depth + 1)
    lines += [f"{tab}}}"]
    return lines


_premium_tree = _offset_tree


def render_transit(plan: BodyPlan) -> list[str]:
    key = plan.body.key
    offsets = sorted(plan.transit["chemical"])
    out = [f"# Transit months by drive (slices 2-3 design § 2): chemical the median Hohmann time "
           f"({plan.hohmann_days:.0f} days) whatever the month; the others by months from the optimum,",
           f"# a departure on day {TRANSIT_DAY} averaged over the same {plan.sampled} cycles:"]
    for off in offsets:
        row = ", ".join(f"{d.key} {plan.transit[d.key][off]}" for d in DRIVES[1:])
        out.append(f"#   {off:+3d}: {row}")
    out.append(f"sr_transit_chemical_{key} = {{ value = {plan.transit['chemical'][offsets[0]]} }}")
    for drive in DRIVES[1:]:
        out += [f"sr_transit_{drive.key}_{key} = {{", "\tvalue = 0"]
        out += _offset_tree(key, plan.transit[drive.key], offsets, 1)
        out.append("}")
    return out + [""]


def render_transit_only(plans: list[TransitPlan]) -> list[str]:
    out = ["# ===== Transit only: a body with no launch window =====",
           f"# One figure per drive, the mean over {MERCURY_SAMPLES} months spread across the span,",
           "# or a constant (FIXED_TRANSIT)."]
    for plan in plans:
        key = plan.body.key
        if key in FIXED_TRANSIT:
            out.append(f"# {plan.body.name}: {FIXED_TRANSIT[key]} months on every drive, a constant (founded the month a fleet leaves)")
        else:
            out.append(f"# {plan.body.name}: the median Hohmann time is {plan.hohmann_days:.0f} days")
        for drive in DRIVES:
            out.append(f"sr_transit_{drive.key}_{key} = {{ value = {plan.transit[drive.key]} }}")
    return out + [""]


def render_values(plans: list[BodyPlan], first: int, last: int, transit_plans: list[TransitPlan]) -> str:
    out = [HEADER, VALUES_PREAMBLE]
    for plan in plans:
        key, ws = plan.body.key, plan.windows
        out.append(f"# ===== {plan.body.name} ({len(ws)} windows) =====")
        # One branch per cycle: the current or next window's optimum month,
        # with the months since the optimum before it as two decimals.
        entries = []
        for i, w in enumerate(ws):
            gap = w.optimum_month - ws[i - 1].optimum_month if i else ws[1].optimum_month - w.optimum_month
            entries.append((w.end, f"{w.optimum_month}.{gap:02d}", f"{month_label(w.start)}–{month_label(w.end)}"))
        out.append(f"sr_window_next_{key} = {{")
        out.append("\tvalue = 0")
        out += _guarded_blocks(entries, first, last)
        out += ["}", f"sr_window_next_optimum_{key} = {{", f"\tvalue = sr_window_next_{key}", "\tfloor = yes", "}",
                f"sr_window_previous_gap_{key} = {{", f"\tvalue = sr_window_next_{key}",
                f"\tsubtract = sr_window_next_optimum_{key}", "\tmultiply = 100", "\tround = yes", "}",
                f"sr_window_months_to_next_{key} = {{", f"\tvalue = sr_window_next_optimum_{key}",
                "\tsubtract = 1", "\tsubtract = te_history_month_index", "\tmin = 0", "}",
                # Months from the next optimum (at most +1, inside its window), or
                # from the previous one where that is nearer; a tie goes to the
                # previous one.
                f"sr_launch_offset_{key} = {{", "\tvalue = te_history_month_index",
                f"\tsubtract = sr_window_next_optimum_{key}", "\tif = {",
                f"\t\tlimit = {{ sr_launch_nearer_previous_{key} <= 0 }}",
                f"\t\tadd = sr_window_previous_gap_{key}", "\t}", "}",
                f"sr_launch_nearer_previous_{key} = {{", "\tvalue = te_history_month_index",
                f"\tsubtract = sr_window_next_optimum_{key}", "\tmultiply = 2",
                f"\tadd = sr_window_previous_gap_{key}", "}", ""]
        # The premium by offset, a binary search on sr_launch_offset_<body>.
        offsets = sorted(plan.premium)
        out.append(f"# Premium by months from the optimum (fraction; 0.35 = +35%), from the mean extra delta-v of {plan.sampled} cycles,")
        out.append("# chemical then nuclear thermal (sr_launch_premium_ntp_<body>, the same delta-v at 9 km/s):")
        for off in offsets:
            lo, hi = plan.spread[off]
            note = "window, free" if -1 <= off <= 1 else f"chemical cycles {lo * 100:.0f}% to {hi * 100:.0f}%"
            out.append(f"#   {off:+3d}: {_num(plan.premium[off]):>7}, NTP {_num(plan.premium_ntp[off]):>6} ({note})")
        for name, table in ((f"sr_launch_premium_{key}", plan.premium), (f"sr_launch_premium_ntp_{key}", plan.premium_ntp)):
            out.append(f"{name} = {{")
            out.append("\tvalue = 0")
            out += _premium_tree(key, table, offsets, 1)
            out.append("}")
        out.append("")
        out += render_transit(plan)
    out += render_transit_only(transit_plans)
    out += render_readers(plans, transit_plans)
    return "\n".join(out)


def render_triggers(plans: list[BodyPlan]) -> str:
    out = [HEADER, TRIGGERS_PREAMBLE]
    for plan in plans:
        key = plan.body.key
        out.append(f"# {plan.body.name}: {len(plan.windows)} windows, sites {', '.join(plan.body.sites)}")
        out.append(f"sr_window_open_{key} = {{ sr_window_months_to_next_{key} <= 0 }}")
    out += ["", IN_PLAY_PREAMBLE]
    for plan in plans:
        out += _in_play(f"sr_window_body_in_play_{plan.body.key}", plan.body.stage, plan.body.sites)
    for body in TRANSIT_ONLY:
        out += _in_play(f"sr_window_{body.key}_in_play", body.stage, body.sites)
    return "\n".join(out) + "\n"


# The solar expansion's switch and its sites (gen_solar_sites.EXPANSION_SITES;
# test_launch_windows.py holds the two equal): out of play while it is off, so an
# unclaimed one then keeps no body's windows in play.
EXPANSION_ON = "te_solar_expansion_on"
EXPANSION_SITES = frozenset({"caloris", "rachmaninoff", "maat_mons", "maxwell_montes", "kraken_mare"})


def _unclaimed(site: str) -> str:
    test = f"NOT = {{ has_global_variable = sr_colony_{site} }}"
    return f"AND = {{ {EXPANSION_ON} = yes {test} }}" if site in EXPANSION_SITES else test


def _in_play(name: str, stage: int, sites: tuple[str, ...]) -> list[str]:
    lines = [f"{name} = {{", "\tOR = {", "\t\tsr_colonies_contested_enabled = yes",
             f"\t\tsr_current_colonization_stage >= {stage}", "\t}"]
    if len(sites) == 1:
        lines.append(f"\t{_unclaimed(sites[0])}")
    else:
        lines.append("\tOR = {")
        lines += [f"\t\t{_unclaimed(site)}" for site in sites]
        lines.append("\t}")
    return lines + ["}"]


def _transit_reader(k: str, cached: bool) -> list[str]:
    """sr_transit_months_<k>: this country's drive's transit now. A window
    body's figures by offset come from the month's cache (the chemical one is
    a constant); Mercury's and the Moon's are constants."""
    lines = [f"sr_transit_months_{k} = {{", f"\tvalue = sr_transit_chemical_{k}"]
    for i, (level, drive) in enumerate(((3, "antimatter"), (2, "torch"), (1, "fusion"))):
        word = "if" if i == 0 else "else_if"
        if cached:
            var = f"sr_window_transit_{drive}_{k}"
            lines.append(f"\t{word} = {{ limit = {{ sr_drive_level >= {level} has_global_variable = {var} }} "
                         f"value = global_var:{var} }}")
        else:
            lines.append(f"\t{word} = {{ limit = {{ sr_drive_level >= {level} }} value = sr_transit_{drive}_{k} }}")
    return lines + ["}"]


def render_readers(plans: list[BodyPlan], transit_plans: list[TransitPlan]) -> list[str]:
    """Per-body readers of the window cache and the stage's minima: the body
    list's boilerplate, so a window body is added in one place (BODIES)."""
    out = [READERS_PREAMBLE]
    for code, plan in enumerate(plans, start=1):
        k = plan.body.key
        out += _transit_reader(k, cached=True)
        out += [
            f"sr_launch_target_cost_{k} = {{",
            "\tvalue = sr_launch_never",
            f"\tif = {{ limit = {{ sr_launch_departs_free = {{ BODY = {k} }} }} value = 0 }}",
            f"\telse_if = {{ limit = {{ sr_launch_target_departs_paid = {{ BODY = {k} }} }} value = sr_window_premium_country_{k} }}",
            "}",
            f"sr_launch_target_months_allowed_{k} = {{",
            f"\tvalue = sr_window_wait_months_{k}",
            "\tmultiply = sr_launch_approach_weight",
            "}",
        ]
        out += [
            f"# {plan.body.name}",
            f"sr_window_body_code_{k} = {{ value = {code} }}",
            f"sr_window_wait_months_{k} = {{",
            "\tvalue = 0",
            f"\tif = {{ limit = {{ has_global_variable = sr_window_wait_{k} }} value = global_var:sr_window_wait_{k} }}",
            "}",
            f"sr_window_premium_now_{k} = {{",
            "\tvalue = 0",
            f"\tif = {{ limit = {{ has_global_variable = sr_window_cost_{k} }} value = global_var:sr_window_cost_{k} }}",
            "}",
            # Until a refresh has cached it (a save from before this curve,
            # loaded mid-month), the date's own figure, never a free launch.
            f"sr_window_premium_now_ntp_{k} = {{",
            "\tvalue = 0",
            f"\tif = {{ limit = {{ has_global_variable = sr_window_cost_ntp_{k} }} value = global_var:sr_window_cost_ntp_{k} }}",
            f"\telse = {{ value = sr_launch_premium_ntp_{k} }}",
            "}",
            f"sr_window_premium_country_{k} = {{",
            f"\tvalue = sr_window_premium_now_{k}",
            f"\tif = {{ limit = {{ sr_launch_has_ntp = yes }} value = sr_window_premium_now_ntp_{k} }}",
            "}",
            # Races Only's draw (sr_launch_best_cost, sr_launch_site_departs): never
            # past the route limit on our drive (gen_solar_sites.ROUTE_LIMIT_MONTHS;
            # the owner, 2026-12-05), so a stage whose worlds are all beyond it
            # waits for a better drive, its bar kept.
            f"sr_launch_cost_{k} = {{",
            "\tvalue = sr_launch_never",
            f"\tif = {{ limit = {{ sr_transit_months_{k} > sr_route_limit_months }} value = sr_launch_never }}",
            f"\telse_if = {{ limit = {{ sr_launch_departs_free = {{ BODY = {k} }} }} value = 0 }}",
            f"\telse_if = {{ limit = {{ sr_launch_departs_paid = {{ BODY = {k} }} }} value = sr_window_premium_country_{k} }}",
            "}",
            f"sr_launch_months_cost_{k} = {{",
            "\tvalue = sr_solar_colonization_goal",
            f"\tmultiply = sr_window_premium_country_{k}",
            "\tdivide = sr_pace_rate_solar_colonization",
            "}",
            f"sr_window_disp_verdict_{k} = {{",
            "\tvalue = 0",
            "\tif = { limit = { has_variable = sr_safe_solar_colonization } value = 2 }",
            # Under Simple and Full the programme has chosen where it goes and weighs
            # that body's own wait (sr_launch_target_departs_paid); Races Only weighs
            # the stage's.
            f"\telse_if = {{ limit = {{ sr_colonies_contested_enabled = yes sr_launch_target_departs_paid = {{ BODY = {k} }} }} value = 1 }}",
            f"\telse_if = {{ limit = {{ NOT = {{ sr_colonies_contested_enabled = yes }} sr_launch_departs_paid = {{ BODY = {k} }} }} value = 1 }}",
            "}",
            f"sr_window_disp_months_saved_{k} = {{",
            "\tvalue = sr_window_stage_wait",
            f"\tif = {{ limit = {{ sr_colonies_contested_enabled = yes }} value = sr_window_wait_months_{k} }}",
            "\tmax = 999",
            "}",
        ]
    for plan in transit_plans:
        out += [f"# {plan.body.name} (no window)"]
        out += _transit_reader(plan.body.key, cached=False)
    out += ["", "# The stage's soonest window among its unclaimed sites (m in the off-window",
            "# rule, spec § 5.2a): 0 while one is open or a world with no window (the Moon,",
            "# Mercury) is left; sr_launch_never when the stage has nothing left. Any scope.",
            "sr_window_stage_wait = {", "\tvalue = sr_launch_never"]
    for plan in plans:
        k = plan.body.key
        out.append(f"\tif = {{ limit = {{ sr_window_body_in_play_{k} = yes }} max = sr_window_wait_months_{k} }}")
    for body in TRANSIT_ONLY:
        out.append(f"\tif = {{ limit = {{ sr_window_{body.key}_in_play = yes }} max = 0 }}")
    # Simple and Full put every body in play, so the stage's wait is 0 while any
    # Mercury world is unclaimed, whoever could go there: the panel asks for the
    # worlds this country may target within its drive's reach instead. The Moon
    # and Mercury first: most countries stop there, and the panel reads this often.
    out += ["}", "", "# The months to the next free launch the panel shows (sr_window_disp_next):",
            "# the stage's wait under Races Only; under Simple and Full, the soonest among",
            "# the bodies in this country's reach (sr_window_reach_<body>), 999 with none.",
            "# Country scope.",
            "sr_window_reach_wait = {", "\tvalue = 999",
            "\tif = { limit = { NOT = { sr_colonies_contested_enabled = yes } } max = sr_window_stage_wait }"]
    for body in TRANSIT_ONLY:
        out.append(f"\telse_if = {{ limit = {{ sr_window_reach_{body.key} = 1 }} max = 0 }}")
    out.append("\telse = {")
    for plan in plans:
        out.append(f"\t\tif = {{ limit = {{ sr_window_reach_{plan.body.key} = 1 }} max = sr_window_wait_months_{plan.body.key} }}")
    out.append("\t}")
    out += ["}", "", "# The cheapest premium this country can launch at now, over the stage's",
            "# unclaimed sites; sr_launch_never when none can depart. Country scope.",
            "sr_launch_best_cost = {", "\tvalue = sr_launch_never"]
    for plan in plans:
        out.append(f"\tmax = sr_launch_cost_{plan.body.key}")
    for body in TRANSIT_ONLY:
        out.append(f"\tif = {{ limit = {{ sr_window_{body.key}_in_play = yes }} max = 0 }}")
    out += ["}", ""]
    return out


VALUES_PREAMBLE = """# Launch windows for Solar System Colonization (Global Commons spec § 5.3).
# Month indices are te_history_month_index's (year * 12 + month, January = 0;
# common/script_values/te_history_values.txt). Any scope. Read once a month by
# sr_launch_windows_refresh_cache (common/scripted_effects/
# sr_launch_window_effects.txt), which caches them in global variables for the
# rest of the script and the panel.
#   sr_window_next_<body>            one branch per cycle, guarded by `year` in
#                                    20-year blocks: the optimum month of the
#                                    current or next window (it switches the
#                                    month after a window closes), and as two
#                                    decimals the months since the optimum
#                                    before it (24395.26: optimum 24395, the
#                                    previous one 26 months earlier). The
#                                    comment is the window, year.month.
#   sr_window_months_to_next_<body>  months to the first month of the current
#                                    or next window (0 while it is open)
#   sr_launch_offset_<body>          signed months from the nearest optimum
#   sr_launch_premium_<body>         the off-window premium at that offset, a
#                                    fraction (0.35 = +35%); 0 in the window
#   sr_launch_premium_ntp_<body>     the same for a nuclear thermal engine: the
#                                    extra delta-v at 9 km/s, not 3.7 (lunar
#                                    colonization design § 9)
# The optima's dates are in docs/engine/launch_windows_report.md.
"""

IN_PLAY_PREAMBLE = """# sr_window_body_in_play_<body>: the body's stage has been reached and it has a
# site nobody has claimed (the sites are the generator's BODIES table;
# sr_sites_generated.txt's sr_establish_colony_effect draws them). An earlier
# stage's body is in play only while a world of it is released (a dead holder
# with no heir, colony record design § 6): those stages are full otherwise.
# Under simple and full colonies the stages are no locks (slices 2-3 design
# § 9): a body is in play while it has an unclaimed world.
# Any scope. sr_window_mercury_in_play and sr_window_moon_in_play: the same for
# Mercury and the Moon's six worlds, never gated (TRANSIT_ONLY).
"""

READERS_PREAMBLE = """# ===== Readers of the window cache (sr_launch_windows_refresh_cache) =====
# sr_window_body_code_<body>    the body's number in BODIES order, for debug
#                               lines, which can't name a $BODY$ (BODY_CODE_LEGEND)
# sr_window_wait_months_<body>  months to its next window, cached (0 if none yet)
# sr_window_premium_now_<body>  this month's premium, cached (0 if none yet)
# sr_window_premium_now_ntp_<body>  the same for nuclear thermal engines (the
#                               date's own figure, sr_launch_premium_ntp_<body>,
#                               if none yet)
# sr_window_premium_country_<body>  country: the one its engines pay, nuclear
#                               thermal with Nuclear Thermal Propulsion
#                               (sr_launch_has_ntp), chemical otherwise. Every
#                               reader below that prices a launch reads this.
# sr_launch_cost_<body>         country: the premium it launches there at now, 0
#                               in a window or with fusion drives, sr_launch_never
#                               if it can't (sr_launch_departs_free / _paid,
#                               common/scripted_triggers/sr_launch_window_triggers.txt)
# sr_launch_months_cost_<body>  country: goal x premium / pace, the months the
#                               premium sets every later colony back
# sr_window_disp_verdict_<body> country, the panel's verdict on launching there
#                               now outside its window: 1 the approach would,
#                               0 it waits, 2 Safe (never off-window)
# sr_transit_months_<body>      country: the months a colony fleet leaving now
#                               takes, by its drive (sr_drive_level), from the
#                               month's cache sr_window_transit_<drive>_<body>
#                               (chemical, a constant, needs none)
# sr_launch_target_cost_<body>  country: the premium a fleet bound for a chosen
#                               world of the body leaves at now (0 in a window or
#                               with a torch), sr_launch_never if it can't
#                               (sr_launch_target_departs_paid: the approach's test
#                               against the body's own wait, not the stage's,
#                               sr_launch_target_months_allowed_<body> = k x it)
"""

TRIGGERS_PREAMBLE = """# Launch windows for Solar System Colonization (Global Commons spec § 5.3).
# sr_window_open_<body>: the body's window (its optimum's calendar month and
# the months either side) is open this month. Any scope. The month ranges are
# the branches of sr_window_months_to_next_<body>
# (common/script_values/sr_launch_windows_generated.txt), so the two can't
# disagree. The cached copy (global variable sr_window_is_open_<body>) is what
# the gate reads; this is the date's own answer, for the window_gate self-check.
"""


def render_transit_report(plans: list[BodyPlan], transit_plans: list[TransitPlan]) -> list[str]:
    lines = ["", "## Transit times", "",
             "The months a colony fleet takes (solar colonization slices 2-3 design § 2), rounded, at least 1, "
             "except the Moon's 0: a fleet founds its world the month it leaves (lunar colonization design § 3.3). "
             "Chemical is the body's median Hohmann time, whatever the month. "
             + " ".join(
                 f"{d.name} ({d.tech}): "
                 + (f"the shortest Lambert transfer within {d.budget_kms:.0f} km/s, from {FUSION_TOF_RANGE[0]} to "
                    f"{FUSION_TOF_RANGE[1]} times the Hohmann time." if d.budget_kms is not None else
                    f"a brachistochrone at {d.accel_g} g, its delta-v capped at {d.cap_kms:,.0f} km/s.")
                 for d in DRIVES[1:])
             + f" By months from the optimum, a departure on day {TRANSIT_DAY} averaged over the premium's "
               "cycles; a better drive is never slower than the one before it.", "",
             "| Body | Chemical | " + " | ".join(f"{d.name}, in a window" for d in DRIVES[1:]) + " |",
             "|---|---|" + "---|" * (len(DRIVES) - 1)]
    for plan in plans:
        window = [-1, 0, 1]
        cells = []
        for d in DRIVES[1:]:
            values = [plan.transit[d.key][o] for o in window]
            cells.append(f"{min(values)}–{max(values)}" if min(values) != max(values) else f"{values[0]}")
        lines.append(f"| {plan.body.name} | {plan.transit['chemical'][0]} | " + " | ".join(cells) + " |")
    for plan in transit_plans:
        lines.append(f"| {plan.body.name} (no window) | {plan.transit['chemical']} | "
                     + " | ".join(str(plan.transit[d.key]) for d in DRIVES[1:]) + " |")
    for plan in plans:
        offsets = sorted(plan.transit["chemical"])
        lines += ["", f"### {plan.body.name}: transit by month", "",
                  "| Months | " + " | ".join(d.name for d in DRIVES[1:]) + " |",
                  "|---|" + "---|" * (len(DRIVES) - 1)]
        for off in offsets:
            lines.append(f"| {off:+d} | " + " | ".join(str(plan.transit[d.key][off]) for d in DRIVES[1:]) + " |")
    return lines


def render_report(plans: list[BodyPlan], first: int, last: int, transit_plans: list[TransitPlan]) -> str:
    lines = [
        "<!-- AUTO-GENERATED by scripts/generators/gen_launch_windows.py - do not edit manually. -->",
        "# Launch windows report",
        "",
        "Computed by `scripts/generators/gen_launch_windows.py` (Global Commons spec § 5.3, § 5.2a) for "
        f"{month_label(first)} to {month_label(last)}. A window is the Hohmann optimum's calendar month and "
        "the months either side. Premiums are `exp(extra delta-v / 3.7 km/s) - 1` against the cycle's best "
        f"window month, the extra delta-v averaged over {PREMIUM_CYCLES} cycles spread across the span; the "
        "spread is the range of the individual cycles' premiums. Delta-v: departure from a 200 km parking "
        f"orbit, capture into an orbit of eccentricity {CAPTURE_ECCENTRICITY} at a tenth of a radius up at a "
        "planet, rendezvous at a small body. Nuclear thermal (NTP) premiums are the same extra delta-v at "
        f"{NTP_EXHAUST_VELOCITY_KMS:g} km/s (Nuclear Thermal Propulsion, lunar colonization design § 9): "
        f"`exp(extra delta-v / {NTP_EXHAUST_VELOCITY_KMS:g} km/s) - 1`, or `(1 + p)^(3.7 / 9) - 1` of the chemical "
        "premium p. A country with the technology pays them; transit is unchanged.",
        "",
        "## Window bodies",
        "",
        "| Body | Stage | Sites | Windows | Mean cycle (months) | Cheapest transfer (km/s, best and worst cycle) |",
        "|---|---|---|---|---|---|",
    ]
    for plan in plans:
        ws = plan.windows
        cycle = (ws[-1].optimum_jd - ws[0].optimum_jd) / (len(ws) - 1) / 30.4375
        lines.append(f"| {plan.body.name} | {plan.body.stage} | {len(plan.body.sites)} | {len(ws)} | "
                     f"{cycle:.1f} | {plan.best_dv[0]:.2f}–{plan.best_dv[1]:.2f} |")
    lines += ["", "Not gated: the Moon, Mercury, the Deep-Space and Interstellar Probes (spec § 5.2).", ""]
    lines += ["## Premium curves", "",
              "Premium by signed months from the optimum. Months −1 to +1 are the window: free. The raw extra "
              "delta-v (km/s) is shown for the window months, where the curve's minimum should fall.", ""]
    for plan in plans:
        offsets = sorted(plan.premium)
        lines.append(f"### {plan.body.name}")
        lines.append("")
        lines.append("| Months | Premium | Cycles range | NTP premium | NTP cycles range | Extra delta-v (km/s) |")
        lines.append("|---|---|---|---|---|---|")
        for off in offsets:
            cells = []
            for premium, spread in ((plan.premium, plan.spread), (plan.premium_ntp, plan.spread_ntp)):
                lo, hi = spread[off]
                cells.append("free" if -1 <= off <= 1 else f"+{premium[off] * 100:,.0f}%")
                cells.append(f"+{lo * 100:,.0f}% to +{hi * 100:,.0f}%")
            lines.append(f"| {off:+d} | " + " | ".join(cells) + f" | {plan.extra_dv[off]:.3f} |")
        best = min((o for o in offsets if -1 <= o <= 1), key=lambda o: plan.extra_dv[o])
        lines.append("")
        lines.append(f"Minimum of the raw curve: month {best:+d}.")
        lines.append("")
    mars = next(p for p in plans if p.body.key == "mars")
    lines += ["## The off-window rule on Mars", "",
              "A full bar launches outside a window when goal × premium ÷ pace ≤ k × m (Standard k = 1, "
              "Ambitious 2; m = months to the next free window), in a 26-month cycle, goal 400, on chemical "
              "and on nuclear thermal (NTP) premiums:", "",
              "| Pace | Standard launches | Ambitious launches | Standard, NTP | Ambitious, NTP |",
              "|---|---|---|---|---|"]
    for pace in (5, 10, 20, 40):
        cells = []
        for premium in (mars.premium, mars.premium_ntp):
            for approach in ("standard", "ambitious"):
                got = launch_offsets(premium, pace, approach)
                cells.append(f"{describe_launches(got)} ({len(got)} in 26)")
        lines.append(f"| {pace} a month | " + " | ".join(cells) + " |")
    lines += ["", "## Historical launches", "",
              "| Body | Mission | Launched | Computed optimum | Days from it | Window |", "|---|---|---|---|---|---|"]
    for plan in plans:
        for name, date, w, days in history_rows(plan):
            lines.append(f"| {plan.body.name} | {name} | {date} | {jd_to_datetime(w.optimum_jd).date()} | "
                         f"{days:+.0f} | {month_label(w.start)}–{month_label(w.end)} |")
    lines += ["", "## Mars windows, 2030–2060", "", "| Window | Optimum | Arrival |", "|---|---|---|"]
    for w in mars.windows:
        if month_index(2030, 1) <= w.optimum_month <= month_index(2060, 12):
            lines.append(f"| {month_label(w.start)}–{month_label(w.end)} | {jd_to_datetime(w.optimum_jd).date()} | "
                         f"{month_label(w.arrival_month)} |")
    lines += render_transit_report(plans, transit_plans)
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Fleet legs (solar colonization slice 6 design §§ 1-2)
# ---------------------------------------------------------------------------
# The eighteen locations a fleet can be at, in the panel's order, each measured
# to one body (gen_space_fleets.FLEET_LOCATIONS reads this table). The Asteroid
# Belt's and the Kuiper Belt's worlds are a location each (the owner,
# 2026-12-05: "it feels very odd that a fleet at Pluto can defend Makemake or
# whatever"), and so are Mercury and Venus (the owner, the same day: "can we
# also split Mercury and Venus into two locations?"); until then the Belt was
# one location on Ceres's legs, the Kuiper Belt one on Pluto's, and Mercury and
# Venus one on Venus's (design § 1.1). A fleet's location is a country variable
# holding the code, so a code keeps its meaning: 2, Mercury and Venus's, is
# Venus, 4, the Belt's, is Ceres, and 9, the Kuiper Belt's, is Pluto; the other
# nine take 10 to 18. The panel's order is the tuple's, not the codes'.
@dataclass(frozen=True)
class Location:
    key: str  # script token: sr_leg_quarters_<drive>_<a>_<b>, sr_fl_<n>_loc's code
    code: int
    name: str
    body: str  # the body its legs are measured to


LOCATIONS = (
    Location("earth", 1, "Earth and the Moon", "earth"),
    Location("mercury", 18, "Mercury", "mercury"),
    Location("venus", 2, "Venus", "venus"),
    Location("mars", 3, "Mars", "mars"),
    Location("ceres", 4, "Ceres", "ceres"),
    Location("vesta", 10, "Vesta", "vesta"),
    Location("psyche", 11, "Psyche", "psyche"),
    Location("pallas", 12, "Pallas", "pallas"),
    Location("hygiea", 13, "Hygiea", "hygiea"),
    Location("jupiter", 5, "the Jupiter system", "jupiter"),
    Location("saturn", 6, "the Saturn system", "saturn"),
    Location("uranus", 7, "the Uranus system", "uranus"),
    Location("neptune", 8, "the Neptune system", "neptune"),
    Location("pluto", 9, "Pluto", "pluto"),
    Location("eris", 14, "Eris", "eris"),
    Location("makemake", 15, "Makemake", "makemake"),
    Location("haumea", 16, "Haumea", "haumea"),
    Location("sedna", 17, "Sedna", "sedna"),
)
LOCATION = {loc.key: loc for loc in LOCATIONS}
WINDOW_BODY_KEYS = frozenset(b.key for b in BODIES)
# The inner locations, among which every leg has a mean-cycle window (design §
# 1.2: "include it only where it matters most"): Mercury, Venus, Mars, Ceres (the
# Belt's, when the Belt was one location on Ceres's legs) and Jupiter. The other
# four of the Belt's worlds are fixed against them all. As cycle legs too
# (2026-12-05) they took the legs file from about 41,000 lines to 83,000; and
# among the Belt's worlds the mutual synodic periods run from 10 to 60 years
# (Ceres and Pallas, all but the same period, 2,300), whose tables ran to
# 463,000.
CYCLE_LOCATIONS = ("mercury", "venus", "mars", "ceres", "jupiter")
# The script's phase counts months from here, so the dividend stays positive
# from the game's start (1836) and its hundredths stay inside the script's
# number range (about two million) to END_DATE: (2136 - 1800) x 1200 = 403,200.
LEG_BASE_MONTH = month_index(1800, 1)
LEG_DV_CAP = 9999.0  # km/s: past every capacity, inside the number range
LEG_SAMPLES = 16  # departures averaged per signed month of a mean-cycle leg, spread across the span
FIXED_SAMPLES = 120  # departures a fixed leg's medians are taken over
R_EARTH = 6_378.137


def leg_kind(a: str, b: str) -> str:
    """exact: Earth's outbound legs, on the bodies' own windows; cycle: returns
    to Earth, Earth to Mercury (which has no window: spec § 5.2) and legs among
    CYCLE_LOCATIONS, on the pair's mean synodic cycle; fixed: the rest, one
    median figure each."""
    if a == "earth":
        return "exact" if LOCATION[b].body in WINDOW_BODY_KEYS else "cycle"
    if b == "earth" or (a in CYCLE_LOCATIONS and b in CYCLE_LOCATIONS):
        return "cycle"
    return "fixed"


LEGS = tuple((a.key, b.key, leg_kind(a.key, b.key)) for a in LOCATIONS for b in LOCATIONS if a.key != b.key)


def system_dv(key: str, v_inf):
    """Delta-v [km/s] between a hyperbolic excess speed and the loose capture
    orbit of the body's system (eccentricity CAPTURE_ECCENTRICITY at a tenth of
    a radius up): a fleet arrives in it, and leaves from it (design § 1.2). A
    small body is a rendezvous: the excess speed itself."""
    if key == "earth":
        mu, rp = MU_EARTH, R_EARTH * 1.1
    elif key in CAPTURE:
        mu, rp = CAPTURE[key]
    else:
        return v_inf
    return np.sqrt(np.asarray(v_inf) ** 2 + 2 * mu / rp) - math.sqrt(mu * (1 + CAPTURE_ECCENTRICITY) / rp)


def parking_dv(v_inf):
    """Departure [km/s] from Earth's 200 km parking orbit (the premium's model)."""
    return np.sqrt(np.asarray(v_inf) ** 2 + 2 * MU_EARTH / R_PARKING) - math.sqrt(MU_EARTH / R_PARKING)


def _pair_cost(a: str, b: str, departures: np.ndarray, parking: bool):
    """cost(dep_index, tof) -> delta-v [km/s] of a Lambert transfer from body a
    at a departure to body b on arrival."""
    a_r, a_v = state(a, departures)

    def cost(dep_index: np.ndarray, tof: np.ndarray) -> np.ndarray:
        r2, v_t = state(b, departures[dep_index] + tof)
        v1, v2 = lambert(a_r[dep_index], r2, tof)
        dep = np.linalg.norm(v1 - a_v[dep_index], axis=-1) * AU_PER_DAY_KMS
        arr = np.linalg.norm(v2 - v_t, axis=-1) * AU_PER_DAY_KMS
        return (parking_dv(dep) if parking else system_dv(a, dep)) + system_dv(b, arr)

    return cost


def pair_hohmann_days(a: str, b: str, departures: np.ndarray) -> np.ndarray:
    pos, _ = state(a, departures)
    tof, _ = arrival_hohmann_days(np.linalg.norm(pos, axis=-1), b, departures)
    return tof


def leg_min_dv(a: str, b: str, departures: np.ndarray, hohmann_days: float, parking: bool) -> np.ndarray:
    """The least delta-v [km/s] over every transfer time, per departure (the
    premium's search, from any body)."""
    nd = departures.size
    cost = _pair_cost(a, b, departures, parking)
    grid = np.geomspace(TOF_RANGE[0], TOF_RANGE[1], TOF_GRID) * hohmann_days
    table = cost(np.repeat(np.arange(nd), TOF_GRID), np.tile(grid, nd)).reshape(nd, TOF_GRID)
    best = np.argmin(table, axis=1)
    lo = grid[np.maximum(best - 1, 0)]
    hi = grid[np.minimum(best + 1, TOF_GRID - 1)]
    idx = np.arange(nd)
    golden = (math.sqrt(5) - 1) / 2
    x1 = hi - golden * (hi - lo)
    x2 = lo + golden * (hi - lo)
    f1, f2 = cost(idx, x1), cost(idx, x2)
    for _ in range(TOF_REFINE_STEPS):
        left = f1 < f2
        hi = np.where(left, x2, hi)
        lo = np.where(left, lo, x1)
        new_x = np.where(left, hi - golden * (hi - lo), lo + golden * (hi - lo))
        new_f = cost(idx, new_x)
        x2, f2, x1, f1 = (np.where(left, x1, new_x), np.where(left, f1, new_f),
                          np.where(left, new_x, x2), np.where(left, new_f, f2))
    return np.minimum(np.minimum(f1, f2), table.min(axis=1))


def leg_fusion(a: str, b: str, departures: np.ndarray, hohmann_days: float, budget_kms,
               parking: bool) -> tuple[np.ndarray, np.ndarray]:
    """(days, delta-v) of the shortest transfer within the budget, per
    departure, as fusion_tof finds it; where none is, the least delta-v over
    the grid, at its time. The budget is one figure, or one per departure
    (rapid response's chemical legs, rapid_leg_figures)."""
    nd = departures.size
    budget_kms = np.broadcast_to(np.asarray(budget_kms, dtype=float), (nd,))
    cost = _pair_cost(a, b, departures, parking)
    grid = np.geomspace(FUSION_TOF_RANGE[0], FUSION_TOF_RANGE[1], FUSION_TOF_GRID) * hohmann_days
    table = cost(np.repeat(np.arange(nd), FUSION_TOF_GRID), np.tile(grid, nd)).reshape(nd, FUSION_TOF_GRID)
    within = table <= budget_kms[:, None]
    found = within.any(axis=1)
    first = np.argmax(within, axis=1)
    hi, lo = grid[first], grid[np.maximum(first - 1, 0)]
    refine = found & (first > 0)
    idx = np.arange(nd)
    for _ in range(FUSION_REFINE_STEPS):
        mid = 0.5 * (lo + hi)
        ok = cost(idx, mid) <= budget_kms
        hi = np.where(refine & ok, mid, hi)
        lo = np.where(refine & ~ok, mid, lo)
    cheapest = np.argmin(table, axis=1)
    days = np.where(found, hi, grid[cheapest])
    return days, cost(idx, days)


def leg_brachistochrone(a: str, b: str, departures: np.ndarray, accel_g: float,
                        cap_kms: float) -> tuple[np.ndarray, np.ndarray]:
    """(days, delta-v) at constant acceleration from body a at departure to
    body b on arrival (brachistochrone_days, from any body): the delta-v is
    acceleration x time, at most the cap."""
    accel = accel_g * G0
    v_max = cap_kms * 1000.0 / 2.0
    origin, _ = state(a, departures)
    days = np.full(departures.shape, 30.0)
    for _ in range(BRACHISTOCHRONE_ITERATIONS):
        target, _ = state(b, departures + days)
        metres = np.linalg.norm(target - origin, axis=-1) * AU_KM * 1000.0
        full = 2.0 * np.sqrt(metres / accel)
        t_accel = v_max / accel
        capped = 2.0 * t_accel + (metres - accel * t_accel ** 2) / v_max
        days = np.where(accel * full / 2.0 > v_max, capped, full) / DAY_S
    return days, brachistochrone_dv(days, accel_g, cap_kms)


def brachistochrone_dv(days, accel_g: float, cap_kms: float):
    """A torch's delta-v [km/s] over a flight of `days`: acceleration x time,
    at most its cap (turning at the midpoint, or coasting at half the cap)."""
    return np.minimum(accel_g * G0 * np.asarray(days) * DAY_S / 1000.0, cap_kms)


def _pair_phase(a: str, b: str, d: np.ndarray) -> np.ndarray:
    """b's longitude at arrival less a's at departure less 180 degrees, wrapped
    to +-pi, on the Hohmann time (_phase, from any body)."""
    origin, _ = state(a, d)
    tof = pair_hohmann_days(a, b, d)
    target, _ = state(b, d + tof)
    diff = np.arctan2(target[:, 1], target[:, 0]) - np.arctan2(origin[:, 1], origin[:, 0]) - np.pi
    return np.remainder(diff + np.pi, 2 * np.pi) - np.pi


def pair_optima(a: str, b: str, jd_start: float, jd_end: float) -> list[float]:
    """Departure JDs of every Hohmann optimum from a to b in the range."""
    d = np.arange(math.floor(jd_start), math.ceil(jd_end) + 1, 4.0)
    f = _pair_phase(a, b, d)
    i = np.nonzero((np.sign(f[:-1]) != np.sign(f[1:])) & (np.abs(f[:-1]) < 1.5) & (np.abs(f[1:]) < 1.5))[0]
    lo, hi, f_lo = d[i], d[i + 1], f[i]
    for _ in range(16):
        mid = 0.5 * (lo + hi)
        f_mid = _pair_phase(a, b, mid)
        same = np.sign(f_mid) == np.sign(f_lo)
        lo, f_lo = np.where(same, mid, lo), np.where(same, f_mid, f_lo)
        hi = np.where(same, hi, mid)
    return [float(r) for r in 0.5 * (lo + hi)]


def mean_motion(key: str) -> float:
    """Radians a day: the mean longitude's rate (Standish), or the mean
    anomaly's (SBDB)."""
    if key in STANDISH:
        return STANDISH[key][1][3] * DEG / 36525.0
    return GAUSS_K / SBDB[key][1] ** 1.5


def synodic_months(a: str, b: str) -> float:
    """The pair's mean synodic period in months: the cycle a leg's window
    repeats on."""
    return 2 * math.pi / abs(mean_motion(a) - mean_motion(b)) / MONTH_DAYS


def month_position(jd: float) -> float:
    """The JD as a month index with a fraction, a departure on TRANSIT_DAY at
    the whole month: the month a script departure in it stands for."""
    dt = jd_to_datetime(jd)
    first = datetime(dt.year, dt.month, 1)
    nxt = datetime(dt.year + (dt.month == 12), dt.month % 12 + 1, 1)
    days = (nxt - first).days
    return month_index(dt.year, dt.month) + ((dt - first).total_seconds() / DAY_S - (TRANSIT_DAY - 1)) / days


def leg_phase(month: int, epoch: int, cycle: int) -> int:
    """The script's sr_leg_phase_<a>_<b>: hundredths of a month into the mean
    cycle, (100 x (month - LEG_BASE_MONTH) + epoch) mod cycle, on a positive
    dividend (C++'s % keeps the dividend's sign)."""
    dividend = 100 * (month - LEG_BASE_MONTH) + epoch
    assert dividend >= 0
    return dividend % cycle


def fold_phase(phase: int, cycle: int) -> int:
    """Signed hundredths from the mean cycle's optimum, in [-cycle/2, cycle/2)."""
    return phase - cycle if 2 * phase >= cycle else phase


def leg_offset(month: int, epoch: int, cycle: int) -> int:
    """Signed whole months from the mean cycle's optimum: the curves' key."""
    return math.floor(fold_phase(leg_phase(month, epoch, cycle), cycle) / 100 + 0.5)


@dataclass
class LegPlan:
    a: str
    b: str
    kind: str
    hohmann_days: float = 0.0
    # cycle legs
    cycle: int = 0  # hundredths of a month
    epoch: int = 0
    optima: int = 0  # optima fitted
    worst_miss: float = 0.0  # months between the mean cycle and a true optimum, at most
    # drive -> offset -> figure (cycle and exact legs; fixed legs at offset 0).
    # Quarters: the fleets' clock ticks four times a month (2026-11-25 design § 1.3).
    quarters: dict = field(default_factory=dict)
    dv: dict = field(default_factory=dict)
    sampled_range: dict = field(default_factory=dict)  # fixed legs: drive -> (quarters lo, hi, dv lo, hi)
    # A fleet of rapid response hulls alone, by its drive (rapid_leg_figures):
    # drive -> offset -> figure, as quarters and dv.
    rapid_quarters: dict = field(default_factory=dict)
    rapid_dv: dict = field(default_factory=dict)


def rapid_leg_figures(a: str, b: str, departures: np.ndarray, hohmann_days: float, parking: bool,
                      chem_capacity: float) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """drive -> (days, delta-v) per departure for a fleet of rapid response hulls
    alone (RAPID_DV_FACTOR): the fastest transfer that spends at most
    RAPID_DV_FACTOR times what an ordinary fleet of its drive spends on the leg.
    Fusion: its budget's multiple (60 km/s for 30). The torch and antimatter: the
    brachistochrone with its cap's multiple, which is faster only where the cap
    binds. Chemical, which has no budget (an ordinary chemical fleet takes the
    cheapest transfer): the multiple of the cheapest transfer leaving that day, so
    a rapid response fleet makes every trip an ordinary one makes on its tank, at
    most the multiple of the chemical capacity, so every month whose cheapest
    transfer fits a full rapid response fleet's tank is open to it. Where no
    transfer is within the budget, the cheapest on the grid (leg_fusion)."""
    out = {}
    for drive in DRIVES:
        if drive.budget_kms is not None:
            out[drive.key] = leg_fusion(a, b, departures, hohmann_days, RAPID_DV_FACTOR * drive.budget_kms, parking)
        elif drive.accel_g is not None:
            out[drive.key] = leg_brachistochrone(a, b, departures, drive.accel_g, RAPID_DV_FACTOR * drive.cap_kms)
        else:
            cheapest = leg_min_dv(a, b, departures, hohmann_days, parking)
            budget = np.minimum(RAPID_DV_FACTOR * cheapest, RAPID_DV_FACTOR * chem_capacity)
            out[drive.key] = leg_fusion(a, b, departures, hohmann_days, budget, parking)
    return out


def _rapid_tables(plan: LegPlan, figures: dict[str, tuple[np.ndarray, np.ndarray]], groups: np.ndarray,
                  chem_tank: float, reduce=np.mean) -> None:
    """Fill plan.rapid_quarters and rapid_dv from rapid_leg_figures, a figure per
    group (offset) by `reduce` over its departures (the mean; the median for a
    fixed leg). A rapid response fleet can always fly an ordinary fleet's
    transfer on its drive, so where that is no slower it takes it: its quarters
    and its delta-v. It takes it too on chemical rockets where its own figure
    costs more than its tank (chem_tank, RAPID_DV_FACTOR x the chemical
    capacity) and the ordinary one doesn't: a departure with no transfer under
    its budget takes the grid's cheapest, over the tank, and the offset's mean
    can carry that over (review of the rapid branch, 2026-12-05: the Kuiper Belt,
    now Pluto, to Mercury and Venus, now Venus, every month). Fusion likewise against its
    budget's multiple, 60 km/s (a rapid fusion fleet's tank is 120, sr_fl_capacity_fusion 60
    x sr_fl_rapid_dv_factor 2): out of Mercury's capture orbit,
    to Mars two months before the mean cycle's optimum and to Jupiter one month before,
    some departures have nothing within 60 km/s (2026-12-05, Mercury a location of its
    own). A better drive is never slower, as the ordinary tables' _never_slower holds."""
    for drive in DRIVES:
        days, dv = figures[drive.key]
        q_table, dv_table = {}, {}
        for off in plan.quarters[drive.key]:
            mask = groups == off
            if not mask.any():
                continue  # a sliver of the phase no month reaches: the caller fills it
            q = quarters_of(float(reduce(days[mask])))
            own = min(LEG_DV_CAP, float(reduce(dv[mask])))
            ordinary = plan.quarters[drive.key][off], plan.dv[drive.key][off]
            tank = (RAPID_DV_FACTOR * drive.budget_kms if drive.budget_kms is not None
                    else chem_tank if drive.accel_g is None else None)
            over = tank is not None and float(_dv_text(drive, own)) > tank >= float(_dv_text(drive, ordinary[1]))
            q_table[off], dv_table[off] = ordinary if ordinary[0] <= q or over else (q, own)
        plan.rapid_quarters[drive.key], plan.rapid_dv[drive.key] = q_table, dv_table
    _never_slower(plan.rapid_quarters)


def _drive_figures(a: str, b: str, departures: np.ndarray, chem_days: np.ndarray, hohmann_days: float,
                   parking: bool) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """drive -> (days, delta-v) per departure. Chemical: its days are given
    (the Hohmann time), its delta-v the least over every transfer time, the
    best of FAR_DAYS in the departure's month."""
    out = {}
    for drive in DRIVES:
        if drive.budget_kms is not None:
            out[drive.key] = leg_fusion(a, b, departures, hohmann_days, drive.budget_kms, parking)
        elif drive.accel_g is not None:
            out[drive.key] = leg_brachistochrone(a, b, departures, drive.accel_g, drive.cap_kms)
        else:
            out[drive.key] = (chem_days, None)
    return out


def _chemical_month_dv(a: str, b: str, months: list[int], hohmann_days: float, parking: bool) -> np.ndarray:
    """The cheapest delta-v of each month's departures on FAR_DAYS."""
    deps = np.array([datetime_to_jd(datetime(*month_of(m), day)) for m in months for day in FAR_DAYS])
    dv = leg_min_dv(a, b, deps, hohmann_days, parking).reshape(len(months), len(FAR_DAYS))
    return dv.min(axis=1)


def _never_slower(quarters: dict[str, dict]) -> None:
    """A better drive is never slower than the one before it, and every leg takes a quarter."""
    previous = None
    for drive in DRIVES:
        table = quarters[drive.key]
        for k in table:
            table[k] = max(1, table[k] if previous is None else min(table[k], previous[k]))
        previous = table


# Mercury by Venus flybys on chemical rockets (the owner, 2026-12-05: "If this
# is easy-ish, let's do it, and if not, just accept it"): straight from Earth's
# parking orbit Mercury costs 12 to 24 km/s, past a chemical fleet's 13 in all
# but a few months, but a probe on chemical rockets gets there cheaply and
# slowly by flying past Venus and then Mercury itself. The basis is MESSENGER:
# launched 2004-08-03, it flew past Venus on 2006-10-24 and 2007-06-05 and
# Mercury three times, and entered Mercury orbit on 2011-03-18, 6.6 years on,
# on about 2.3 km/s of its own. The route here: the chemical leg to Venus, then
# MESSENGER's last Venus flyby to orbit insertion, about 3.8 years and 2.3 km/s.
# The Venus leg's delta-v includes a capture at Venus a flyby wouldn't pay, so
# the route costs a little more than it should. Only the ordinary chemical
# table, and only into Mercury: an ordinary fleet takes the cheaper of the two
# each month (its rule, the month's cheapest transfer). The flyby goes in after
# rapid response's tables are built against the direct transfer, so they stay
# direct (fastest within twice the departure's cheapest, at most 26 km/s, which
# fits in every month from Earth), and a rapid fleet carrying less than that leg
# takes its drive's ordinary leg, the flyby, as the slots' leg readers already
# choose; where no direct transfer fits its tank and the flyby does (from Hygiea
# and the Kuiper Belt), its table takes the flyby, as _rapid_tables would. Built
# before, a rapid table compared with the flyby and lost the direct transfer
# where that was faster than its own (two months before the optimum: 14 weeks at
# 16.4 km/s, not 16 at 26). From Venus itself the leg stays direct (7.9 km/s at
# the mean optimum, within reach). The
# Simple Colonies and Races Only transit to Mercury (TRANSIT_ONLY, 4 months on
# chemical) has no propellant test and is unchanged.
#
# The way out runs the same route backwards (coordinator, relaying the owner's
# "a flyby route for chemical rockets": a route in that strands its fleets, the
# AI's disbanded, doesn't meet it). Every direct chemical leg out of Mercury but
# Venus's is past the 13 km/s tank (Earth 16.1, Mars 25.2, Jupiter 18.2 at the
# mean cycle's optimum). From Mercury to b: the tail reversed, then the chemical
# leg Venus to b (home for Earth) leaving the month the tail ends; to Venus, the
# tail alone. The reversed tail is the inbound one by symmetry, not a flown
# mission. The Venus leg's delta-v counts a departure from Venus's capture orbit
# a flyby wouldn't pay, the same slight overstatement as the way in; the tail
# alone, Mercury to Venus, ends on a pass of Venus rather than in its capture
# orbit, a slight understatement. The same rules as the way in: the ordinary
# table takes the cheaper, so Mercury to Venus is the tail (3.8 years at 2.3
# km/s, not 9 weeks at 7.9), and rapid response's tables, built first, stay
# direct where its tank holds them.
FLYBY_TARGET, FLYBY_VIA = "mercury", "venus"
FLYBY_TAIL_DAYS = (datetime(2011, 3, 18) - datetime(2007, 6, 5)).days  # 1,382: 3.8 years
FLYBY_TAIL_DV = 2.3  # km/s
FLYBY_TAIL_MONTHS = round(FLYBY_TAIL_DAYS / MONTH_DAYS)  # 45: the way out's Venus leg leaves this much later


def window_offset(month: int, optima: list[int]) -> int:
    """sr_launch_offset_<body> for a month: signed months from the next window's
    optimum (at most +1, inside its window), or from the previous one where that
    is nearer, a tie to the previous."""
    nxt = next(i for i, o in enumerate(optima) if o + 1 >= month)
    off = month - optima[nxt]
    if nxt and month - optima[nxt - 1] <= optima[nxt] - month:
        off = month - optima[nxt - 1]
    return off


def venus_leg_at(leg: LegPlan, month: int, venus_optima: list[int]) -> tuple[int, float]:
    """(quarters, delta-v) of a chemical leg to or from Venus leaving in a month:
    by the window's offset (Earth's exact leg to Venus), the mean cycle's (a cycle
    leg), or its one figure (fixed)."""
    q, dv = leg.quarters["chemical"], leg.dv["chemical"]
    if leg.kind == "exact":
        off = window_offset(month, venus_optima)
        off = min(q, key=lambda k: (abs(k - off), abs(k)))  # past the table's edge, its last month
    elif leg.kind == "cycle":
        off = leg_offset(month, leg.epoch, leg.cycle)
    else:
        off = 0
    return q[off], dv[off]


def flyby_figure(via: LegPlan, months: list[int], venus_optima: list[int]) -> tuple[int, float]:
    """(quarters, delta-v) of the Venus flyby route over these departure months:
    the leg to Venus in each, its mean, then the tail (FLYBY_TAIL_DAYS,
    FLYBY_TAIL_DV)."""
    legs = [venus_leg_at(via, m, venus_optima) for m in months]
    days = float(np.mean([q for q, _ in legs])) * QUARTER_DAYS + FLYBY_TAIL_DAYS
    return quarters_of(days), float(np.mean([dv for _, dv in legs])) + FLYBY_TAIL_DV


def flyby_out_figure(onward: LegPlan | None, months: list[int], venus_optima: list[int]) -> tuple[int, float]:
    """(quarters, delta-v) of the way out by Venus flybys over these departure
    months from Mercury: the tail, then the leg from Venus (`onward`) leaving
    FLYBY_TAIL_MONTHS later, its mean; to Venus (`onward` None), the tail alone."""
    if onward is None:
        return quarters_of(FLYBY_TAIL_DAYS), FLYBY_TAIL_DV
    legs = [venus_leg_at(onward, m + FLYBY_TAIL_MONTHS, venus_optima) for m in months]
    days = FLYBY_TAIL_DAYS + float(np.mean([q for q, _ in legs])) * QUARTER_DAYS
    return quarters_of(days), FLYBY_TAIL_DV + float(np.mean([dv for _, dv in legs]))


def _take_flyby(plan: LegPlan, off: int, figure: tuple[int, float], chem_tank: float) -> None:
    """The ordinary chemical leg at an offset takes the flyby where it costs less;
    rapid response's takes it too where its own (direct) figure is past its tank
    and the flyby isn't, _rapid_tables' rule (from Hygiea and the Kuiper Belt no
    direct transfer fits 26 km/s)."""
    if figure[1] >= plan.dv["chemical"][off]:
        return
    plan.quarters["chemical"][off], plan.dv["chemical"][off] = figure[0], min(LEG_DV_CAP, figure[1])
    shown = lambda v: float(_dv_text(DRIVES[0], v))  # noqa: E731
    if shown(plan.rapid_dv["chemical"][off]) > chem_tank >= shown(plan.dv["chemical"][off]):
        plan.rapid_quarters["chemical"][off] = plan.quarters["chemical"][off]
        plan.rapid_dv["chemical"][off] = plan.dv["chemical"][off]


def plan_cycle_leg(a: str, b: str, first: int, last: int, chem_capacity: float,
                   flyby: Callable[[list[int]], tuple[int, float]] | None = None) -> LegPlan:
    ba, bb = LOCATION[a].body, LOCATION[b].body
    jd0 = datetime_to_jd(datetime(month_of(first)[0] - 10, 1, 1))
    jd1 = datetime_to_jd(datetime(month_of(last)[0] + 10, 1, 1))
    optima = pair_optima(ba, bb, jd0, jd1)
    pos = np.array([month_position(jd) for jd in optima])
    cycle = int(round(100 * synodic_months(ba, bb)))
    angles = 2 * np.pi * np.remainder(-100 * (pos - LEG_BASE_MONTH), cycle) / cycle
    epoch = int(round(cycle * math.atan2(np.mean(np.sin(angles)), np.mean(np.cos(angles))) / (2 * np.pi))) % cycle
    misses = [abs(fold_phase(int(round(100 * (p - LEG_BASE_MONTH) + epoch)) % cycle, cycle)) / 100
              for p in pos if first <= p <= last]
    plan = LegPlan(a, b, "cycle", cycle=cycle, epoch=epoch, optima=len(misses), worst_miss=max(misses))
    # From Earth (to Mercury, which has no window), the 200 km parking orbit, as
    # Earth's exact legs; from anywhere else, the loose capture orbit.
    parking = a == "earth"
    plan.hohmann_days = float(np.median(pair_hohmann_days(ba, bb, np.array(optima))))
    # Every month of the span by its offset in the mean cycle; LEG_SAMPLES of
    # each, spread across the span.
    by_offset: dict[int, list[int]] = {}
    for m in range(first, last + 1):
        by_offset.setdefault(leg_offset(m, epoch, cycle), []).append(m)
    offsets = sorted(by_offset)
    chosen = {}
    for off in offsets:
        ms = by_offset[off]
        step = max(1, len(ms) // LEG_SAMPLES)
        chosen[off] = ms[::step][:LEG_SAMPLES]
    flat = [m for off in offsets for m in chosen[off]]
    groups = np.array([off for off in offsets for _ in chosen[off]])
    deps = np.array([datetime_to_jd(datetime(*month_of(m), TRANSIT_DAY)) for m in flat])
    chem_dv = _chemical_month_dv(ba, bb, flat, plan.hohmann_days, parking=parking)
    figures = _drive_figures(ba, bb, deps, np.full(deps.shape, plan.hohmann_days), plan.hohmann_days, parking)
    for drive in DRIVES:
        days, dv = figures[drive.key]
        if dv is None:
            dv = chem_dv
        plan.quarters[drive.key] = {off: quarters_of(float(np.mean(days[groups == off]))) for off in offsets}
        plan.dv[drive.key] = {off: min(LEG_DV_CAP, float(np.mean(dv[groups == off]))) for off in offsets}
    # A sliver of the phase no whole month reaches (the month steps it 100
    # hundredths, so some residues of the cycle never come up) still needs a
    # branch: it reads its nearer neighbour's figures.
    for off in cycle_bounds(cycle):
        if off not in offsets:
            near = min(offsets, key=lambda o: (abs(o - off), abs(o)))
            for drive in DRIVES:
                plan.quarters[drive.key][off] = plan.quarters[drive.key][near]
                plan.dv[drive.key][off] = plan.dv[drive.key][near]
    _never_slower(plan.quarters)
    _rapid_tables(plan, rapid_leg_figures(ba, bb, deps, plan.hohmann_days, parking, chem_capacity), groups,
                  RAPID_DV_FACTOR * chem_capacity)
    for off in cycle_bounds(cycle):
        if off not in offsets:
            near = min(offsets, key=lambda o: (abs(o - off), abs(o)))
            for drive in DRIVES:
                plan.rapid_quarters[drive.key][off] = plan.rapid_quarters[drive.key][near]
                plan.rapid_dv[drive.key][off] = plan.rapid_dv[drive.key][near]
    if flyby is not None:  # into or out of Mercury: by Venus flybys, over each offset's months (a sliver its neighbour's)
        for off in plan.dv["chemical"]:
            near = off if off in chosen else min(offsets, key=lambda o: (abs(o - off), abs(o)))
            _take_flyby(plan, off, flyby(chosen[near]), RAPID_DV_FACTOR * chem_capacity)
    return plan


def plan_fixed_leg(a: str, b: str, first: int, last: int, chem_capacity: float,
                   flyby: Callable[[list[int]], tuple[int, float]] | None = None) -> LegPlan:
    ba, bb = LOCATION[a].body, LOCATION[b].body
    months = sorted({int(m) for m in np.linspace(first, last, FIXED_SAMPLES).round()})
    deps = np.array([datetime_to_jd(datetime(*month_of(m), TRANSIT_DAY)) for m in months])
    plan = LegPlan(a, b, "fixed")
    plan.hohmann_days = float(np.median(pair_hohmann_days(ba, bb, deps)))
    chem_dv = _chemical_month_dv(ba, bb, months, plan.hohmann_days, parking=False)
    figures = _drive_figures(ba, bb, deps, np.full(deps.shape, plan.hohmann_days), plan.hohmann_days, False)
    for drive in DRIVES:
        days, dv = figures[drive.key]
        if dv is None:
            dv = chem_dv
        samples = [quarters_of(float(d)) for d in days]
        plan.quarters[drive.key] = {0: quarters_of(float(np.median(days)))}
        plan.dv[drive.key] = {0: min(LEG_DV_CAP, float(np.median(dv)))}
        plan.sampled_range[drive.key] = (min(samples), max(samples), float(np.min(dv)), float(np.max(dv)))
    _never_slower(plan.quarters)
    _rapid_tables(plan, rapid_leg_figures(ba, bb, deps, plan.hohmann_days, False, chem_capacity),
                  np.zeros(deps.size, dtype=int), RAPID_DV_FACTOR * chem_capacity, reduce=np.median)
    if flyby is not None:  # into or out of Mercury: by Venus flybys (a fixed leg by Venus: its one figure)
        figure = flyby(months)
        _take_flyby(plan, 0, figure, RAPID_DV_FACTOR * chem_capacity)
        if plan.dv["chemical"][0] == figure[1]:  # every sample flies it: the range is its one figure
            plan.sampled_range["chemical"] = (figure[0], figure[0], figure[1], figure[1])
    return plan


def plan_exact_leg(b: str, body_plans: list[BodyPlan], chem_capacity: float) -> LegPlan:
    """Earth to a location: the body's own windows. Quarters are its transit
    table's, from the same departures and days as the colony fleets' months;
    delta-v new, by the same offsets: chemical a month's cheapest transfer (the
    premium's), fusion the transfer its transit takes, the torches acceleration
    x time, from the 200 km parking orbit. Rapid response's from the same
    departures (rapid_leg_figures)."""
    body = LOCATION[b].body
    bp = next(p for p in body_plans if p.body.key == body)
    plan = LegPlan("earth", b, "exact", hohmann_days=bp.hohmann_days)
    offsets = sorted(bp.transit["chemical"])
    deps, groups = [], []
    for w in bp.cycles:
        for off in offsets:
            deps.append(datetime_to_jd(datetime(*month_of(w.optimum_month + off), TRANSIT_DAY)))
            groups.append(off)
    deps, groups = np.array(deps), np.array(groups)
    for drive in DRIVES:
        plan.quarters[drive.key] = dict(bp.transit_quarters[drive.key])
        if drive.budget_kms is not None:
            _, dv = leg_fusion("earth", body, deps, bp.hohmann_days, drive.budget_kms, parking=True)
        elif drive.accel_g is not None:
            _, dv = leg_brachistochrone("earth", body, deps, drive.accel_g, drive.cap_kms)
        else:
            plan.dv[drive.key] = {off: bp.chem_dv[off] for off in offsets}
            continue
        plan.dv[drive.key] = {off: min(LEG_DV_CAP, float(np.mean(dv[groups == off]))) for off in offsets}
    _rapid_tables(plan, rapid_leg_figures("earth", body, deps, bp.hohmann_days, True, chem_capacity), groups,
                  RAPID_DV_FACTOR * chem_capacity)
    return plan


_LEG_CACHE: dict[tuple[int, int, float], list[LegPlan]] = {}


def plan_legs(root: Path = ROOT) -> list[LegPlan]:
    body_plans, first, last = plan_all(root)
    chem_capacity = fleet_capacity("chemical", root)
    key = (first, last, chem_capacity)
    if key not in _LEG_CACHE:
        venus_optima = [w.optimum_month for w in next(p for p in body_plans if p.body.key == FLYBY_VIA).windows]
        plans: dict[tuple[str, str], LegPlan] = {}

        def flyby_for(a: str, b: str):
            """The Venus flyby figure for a leg into Mercury (but Venus's) or out of it, or None."""
            if b == FLYBY_TARGET and a != FLYBY_VIA:
                via = plans[(a, FLYBY_VIA)]
                return lambda months: flyby_figure(via, months, venus_optima)
            if a == FLYBY_TARGET:
                onward = None if b == FLYBY_VIA else plans[(FLYBY_VIA, b)]
                return lambda months: flyby_out_figure(onward, months, venus_optima)
            return None

        # Mercury's legs last: their chemical tables read the legs to and from Venus.
        for a, b, kind in sorted(LEGS, key=lambda leg: FLYBY_TARGET in leg[:2]):
            if kind == "exact":
                plans[(a, b)] = plan_exact_leg(b, body_plans, chem_capacity)
            elif kind == "cycle":
                plans[(a, b)] = plan_cycle_leg(a, b, first, last, chem_capacity, flyby_for(a, b))
            else:
                plans[(a, b)] = plan_fixed_leg(a, b, first, last, chem_capacity, flyby_for(a, b))
        _LEG_CACHE[key] = [plans[(a, b)] for a, b, _ in LEGS]
    return _LEG_CACHE[key]


def _dv_text(drive: Drive, x: float) -> str:
    """Delta-v as the script stores it: tenths of a km/s for chemical and
    fusion, whole km/s for the torches."""
    return _num(round(x, 1)) if drive.accel_g is None else str(int(round(x)))


def _segments(table: dict[int, str], bounds: dict[int, tuple[int, int]]) -> list[tuple[int, int, str, str]]:
    """(lo, hi, value, comment) runs over the reader's variable, equal
    neighbours merged: bounds[offset] is the half-open range of the variable
    that offset covers."""
    runs: list[list] = []
    for off in sorted(bounds, key=lambda o: bounds[o][0]):
        lo, hi = bounds[off]
        if runs and runs[-1][2] == table[off] and runs[-1][1] == lo:
            runs[-1][1] = hi
            runs[-1][4].append(off)
        else:
            runs.append([lo, hi, table[off], None, [off]])
    out = []
    for lo, hi, value, _, offs in runs:
        label = f"offset {offs[0]:+d}" if len(offs) == 1 else f"offsets {offs[0]:+d} to {offs[-1]:+d}"
        out.append((lo, hi, value, label))
    return out


def _range_tree(var: str, segs: list[tuple[int, int, str, str]], depth: int) -> list[str]:
    """A binary search on `var` over contiguous half-open runs."""
    tab = "\t" * depth
    if len(segs) == 1:
        return [f"{tab}value = {segs[0][2]} # {segs[0][3]}"]
    mid = len(segs) // 2
    lines = [f"{tab}if = {{", f"{tab}\tlimit = {{ {var} < {segs[mid][0]} }}"]
    lines += _range_tree(var, segs[:mid], depth + 1)
    lines += [f"{tab}}}", f"{tab}else = {{"]
    lines += _range_tree(var, segs[mid:], depth + 1)
    lines += [f"{tab}}}"]
    return lines


def cycle_bounds(cycle: int) -> dict[int, list[tuple[int, int]]]:
    """offset -> the half-open ranges of sr_leg_phase_<a>_<b> (hundredths) it
    covers: the curves' keys as leg_offset gives them, read back from the
    phase directly so the script needs no rounding of a negative number."""
    out: dict[int, list[tuple[int, int]]] = {}
    phase = 0
    while phase < cycle:
        off = math.floor(fold_phase(phase, cycle) / 100 + 0.5)
        start = phase
        while phase < cycle and math.floor(fold_phase(phase, cycle) / 100 + 0.5) == off:
            phase += 1
        out.setdefault(off, []).append((start, phase))
    return out


def _offsets_label(offs: list[int]) -> str:
    if len(offs) == 1:
        return f"offset {offs[0]:+d}"
    return f"offsets {offs[0]:+d} to {offs[-1]:+d}" if len(offs) > 2 else f"offsets {offs[0]:+d}, {offs[1]:+d}"


def _cycle_tree(var: str, table: dict[int, str], cycle: int) -> list[str]:
    bounds = cycle_bounds(cycle)
    pieces = sorted(((lo, hi, off) for off, rs in bounds.items() for lo, hi in rs))
    runs: list[list] = []
    for lo, hi, off in pieces:
        if runs and runs[-1][2] == table[off]:
            runs[-1][1] = hi
            if off not in runs[-1][3]:
                runs[-1][3].append(off)
        else:
            runs.append([lo, hi, table[off], [off]])
    segs = [(lo, hi, value, _offsets_label(offs)) for lo, hi, value, offs in runs]
    if len(segs) == 1:
        return [f"\tvalue = {segs[0][2]} # every month"]
    return _range_tree(var, segs, 1)


def _offset_table(var: str, table: dict[int, str]) -> list[str]:
    """A reader by a signed offset `var` (sr_launch_offset_<body>), equal
    neighbours merged; one figure when every offset has the same."""
    segs = _segments(table, {o: (o, o + 1) for o in table})
    if len(segs) == 1:
        return [f"\tvalue = {segs[0][2]}"]
    return ["\tvalue = 0"] + _range_tree(var, segs, 1)


def _leg_reader(plan: LegPlan, name: str, table: dict[int, str]) -> list[str]:
    """One leg's reader for one drive: by the window body's offset (exact), the
    mean cycle's phase (cycle) or one figure (fixed)."""
    if plan.kind == "exact":
        return [f"{name} = {{", *_offset_table(f"sr_launch_offset_{LOCATION[plan.b].body}", table), "}"]
    if plan.kind == "cycle":
        tree = _cycle_tree(f"sr_leg_phase_{plan.a}_{plan.b}", table, plan.cycle)
        return [f"{name} = {{"] + ([] if len(tree) == 1 else ["\tvalue = 0"]) + tree + ["}"]
    return [f"{name} = {{ value = {table[0]} }}"]


def render_legs(plans: list[LegPlan]) -> str:
    out = [HEADER, LEGS_PREAMBLE]
    for plan in plans:
        a, b = plan.a, plan.b
        la, lb = LOCATION[a], LOCATION[b]
        out.append(f"# ===== {la.name} to {lb.name} ({plan.kind}) =====")
        if plan.kind == "exact":
            out.append(f"# The {lb.body} window body's legs: quarters and delta-v by sr_launch_offset_{lb.body}.")
        elif plan.kind == "cycle":
            var = f"sr_leg_phase_{a}_{b}"
            out += [f"# Mean cycle {plan.cycle / 100:.2f} months, epoch {plan.epoch}: within {plan.worst_miss:.2f} "
                    f"months of every one of {plan.optima} optima.",
                    f"{var} = {{",
                    "\tvalue = te_history_month_index",
                    f"\tsubtract = {LEG_BASE_MONTH}",
                    "\tmultiply = 100",
                    f"\tadd = {plan.epoch}",
                    f"\tmodulo = {plan.cycle}",
                    "}"]
        for drive in DRIVES:
            for name, table in (("quarters", {o: str(v) for o, v in plan.quarters[drive.key].items()}),
                                ("dv", {o: _dv_text(drive, v) for o, v in plan.dv[drive.key].items()})):
                out += _leg_reader(plan, f"sr_leg_{name}_{drive.key}_{a}_{b}", table)
        # Rapid response (RAPID_DV_FACTOR, rapid_leg_figures): its own drive's
        # legs at the larger delta-V; where they are the same as its drive's
        # ordinary legs (the torches where their cap doesn't bind), those.
        for drive in DRIVES:
            for name, table, ordinary in (
                    ("quarters", {o: str(v) for o, v in plan.rapid_quarters[drive.key].items()},
                     {o: str(v) for o, v in plan.quarters[drive.key].items()}),
                    ("dv", {o: _dv_text(drive, v) for o, v in plan.rapid_dv[drive.key].items()},
                     {o: _dv_text(drive, v) for o, v in plan.dv[drive.key].items()})):
                reader = f"sr_leg_{name}_rapid_{drive.key}_{a}_{b}"
                if table == ordinary:
                    out.append(f"{reader} = {{ value = sr_leg_{name}_{drive.key}_{a}_{b} }}")
                else:
                    out += _leg_reader(plan, reader, table)
        out.append("")
    # The cheapest leg out of each location but Earth, at any phase, by drive
    # (review of #2355): a fleet with less propellant, away from a dock, can
    # never leave (sr_fl_<n>_stranded; the AI disbands such a fleet once its
    # supply is out). Rapid response's too: short of its own leg it flies its
    # drive's (the owner, 2026-12-05), and no rapid leg costs less.
    out.append("# ===== The cheapest leg out of each location, at any phase =====")
    for la in LOCATIONS[1:]:
        for drive in DRIVES:
            dvs = [float(_dv_text(drive, v)) for p in plans if p.a == la.key for v in p.dv[drive.key].values()]
            out.append(f"sr_leg_dv_min_from_{drive.key}_{la.key} = {{ value = {_num(min(dvs))} }}")
    out.append("")
    # The leg home from each location but Earth at its best month, by drive
    # (colony ships design § 5, the owner's rule for the AI's colony fleets):
    # a fleet of colony ships away from a dock with less propellant can never
    # come home (sr_fl_<n>_cf_never_home).
    out.append("# ===== The leg home to Earth at its best month =====")
    for la in LOCATIONS[1:]:
        for drive in DRIVES:
            dvs = [float(_dv_text(drive, v)) for p in plans if p.a == la.key and p.b == LOCATIONS[0].key
                   for v in p.dv[drive.key].values()]
            out.append(f"sr_leg_dv_best_{drive.key}_{la.key}_earth = {{ value = {_num(min(dvs))} }}")
    out.append("")
    # The leg out from Earth to each location at its best month, by drive (the
    # review of the colony ships PR): a colony ship whose drive's propellant is
    # less can never make the trip (sr_cf_reach_ever_<loc>, Colony Fleets' hold
    # line and the Target button's hover).
    out.append("# ===== The leg out from Earth at its best month =====")
    for lb in LOCATIONS[1:]:
        for drive in DRIVES:
            dvs = [float(_dv_text(drive, v)) for p in plans if p.a == LOCATIONS[0].key and p.b == lb.key
                   for v in p.dv[drive.key].values()]
            out.append(f"sr_leg_dv_best_{drive.key}_earth_{lb.key} = {{ value = {_num(min(dvs))} }}")
    out.append("")
    return "\n".join(out)


LEGS_PREAMBLE = """# The legs between the eighteen fleet locations (solar colonization slice 6 design
# §§ 1.2-2, docs/superpowers/archive/specs/2026-10-26-solar-colonization-fleets-design.md),
# for every ordered pair and drive (chemical, fusion, torch, antimatter):
#   sr_leg_quarters_<drive>_<a>_<b>  the quarter-months the leg takes, leaving
#                                    this month: ticks of the fleets' clock, four
#                                    a month (2026-11-25 design § 1.3,
#                                    docs/superpowers/specs/2026-11-25-space-fleet-clock-and-battles-design.md)
#   sr_leg_dv_<drive>_<a>_<b>        its delta-v, km/s (tenths for chemical and
#                                    fusion, whole for the torches)
#   sr_leg_*_rapid_<drive>_<a>_<b>   a fleet of rapid response hulls alone: its own
#                                    drive at sr_fl_rapid_dv_factor times the
#                                    delta-V, the fastest transfer that buys; it
#                                    flies its drive's ordinary leg instead when
#                                    it carries less than this one's delta-v
# Three kinds of leg:
#   exact  Earth to a location with a window: the body's own windows
#          (sr_launch_offset_<body>), from the departures its colony fleets'
#          transit is measured on
#   cycle  back to Earth, Earth to Mercury (no window), and among Mercury,
#          Venus, Mars, Ceres and Jupiter:
#          the pair's mean synodic cycle, sr_leg_phase_<a>_<b> (hundredths of a
#          month into it, from 1800 so the dividend is positive; a curve reads it
#          directly, so no negative number is rounded)
#   fixed  the rest: one median figure each
# Departure from a planet's system starts in the loose capture orbit (e = 0.9) a
# fleet arrives in; from Earth, in its 200 km parking orbit. Into and out of
# Mercury on chemical rockets, the cheaper of the direct transfer and MESSENGER's
# route by Venus flybys (the leg to Venus, then 1,382 days and 2.3 km/s; out, the
# same backwards; FLYBY_*). Read
# when a fleet departs and when the panel draws its row: no cache. Any scope.
"""


def render_legs_report(plans: list[LegPlan]) -> list[str]:
    lines = ["", "## Fleets' legs", "",
             "The legs between the eighteen fleet locations (solar colonization slice 6 design § 1.2), in "
             "`common/script_values/sr_fleet_legs_generated.txt`. Each location is measured to one body: "
             + ", ".join(f"{loc.name} to {loc.body.capitalize()}" for loc in LOCATIONS[1:]) + ". "
             "Departure from a planet's system starts in its loose capture orbit (eccentricity "
             f"{CAPTURE_ECCENTRICITY}), from Earth in the 200 km parking orbit; arrival is that capture orbit, "
             "a rendezvous at a small body. Chemical's delta-v is the cheapest transfer of the departure's "
             "month (into Mercury, from anywhere but Venus, the cheaper of that and MESSENGER's route by Venus "
             f"flybys: the chemical leg to Venus in the same months, then {FLYBY_TAIL_DAYS:,} days and "
             f"{FLYBY_TAIL_DV} km/s, MESSENGER's last Venus flyby to Mercury orbit; out of Mercury, the same "
             f"backwards: that tail, then the chemical leg from Venus {FLYBY_TAIL_MONTHS} months later, or "
             "to Venus the tail alone); fusion's the shortest transfer within its budget; a torch's acceleration × time, at most its cap. "
             f"Times are in quarter-months (a quarter is {QUARTER_DAYS:.2f} days: the fleets' clock ticks on the 1st, "
             "8th, 15th and 22nd), rounded, at least 1; a better drive is never slower.", "",
             "| Leg | Kind | Cycle (months) | Mean cycle's worst miss (months) | "
             + " | ".join(f"{d.name}, quarters · km/s" for d in DRIVES) + " |",
             "|---|---|---|---|" + "---|" * len(DRIVES)]
    for plan in plans:
        la, lb = LOCATION[plan.a], LOCATION[plan.b]
        cells = []
        for d in DRIVES:
            q, v = plan.quarters[d.key], plan.dv[d.key]
            key = 0 if 0 in q else sorted(q)[len(q) // 2]
            cells.append(f"{q[key]} · {_dv_text(d, v[key])}")
        cyc = f"{plan.cycle / 100:.2f}" if plan.kind == "cycle" else "—"
        miss = f"{plan.worst_miss:.2f}" if plan.kind == "cycle" else "—"
        lines.append(f"| {la.name} → {lb.name} | {plan.kind} | {cyc} | {miss} | " + " | ".join(cells) + " |")
    lines += ["", "The figures above are at the optimum (offset 0) for exact and cycle legs, the median for fixed ones.", "",
              "### Rapid response's legs", "",
              f"A fleet of rapid response hulls alone flies at its own drive with {RAPID_DV_FACTOR:g} times its "
              "delta-V (`RAPID_DV_FACTOR`; the owner, 2026-12-05): its propellant, and what each leg may spend, on "
              f"the fastest transfer that allows. Fusion: the shortest transfer within "
              f"{RAPID_DV_FACTOR * DRIVES[1].budget_kms:g} km/s. The torch and antimatter: the brachistochrone with "
              "the cap multiplied, faster only where the cap binds. Chemical: the shortest transfer within "
              f"{RAPID_DV_FACTOR:g} times the departure's cheapest, at most {RAPID_DV_FACTOR:g} times a chemical "
              "fleet's propellant. Where an ordinary fleet's transfer on the same drive is no slower, its figures. "
              "The same offsets as above.", "",
              "| Leg | " + " | ".join(f"{d.name}, rapid response, quarters · km/s" for d in DRIVES) + " |",
              "|---|" + "---|" * len(DRIVES)]
    for plan in plans:
        la, lb = LOCATION[plan.a], LOCATION[plan.b]
        cells = []
        for d in DRIVES:
            q, v = plan.rapid_quarters[d.key], plan.rapid_dv[d.key]
            key = 0 if 0 in q else sorted(q)[len(q) // 2]
            cells.append(f"{q[key]} · {_dv_text(d, v[key])}")
        lines.append(f"| {la.name} → {lb.name} | " + " | ".join(cells) + " |")
    lines.append("")
    for plan in plans:
        if plan.kind != "cycle":
            continue
        la, lb = LOCATION[plan.a], LOCATION[plan.b]
        lines += [f"### {la.name} → {lb.name}: by months from the mean cycle's optimum", "",
                  f"Mean cycle {plan.cycle / 100:.2f} months, epoch {plan.epoch} hundredths from 1800.01; "
                  f"the fitted cycle is within {plan.worst_miss:.2f} months of each of the span's {plan.optima} "
                  "true optima.", "",
                  "| Months | " + " | ".join(f"{d.name} (quarters · km/s)" for d in DRIVES) + " |",
                  "|---|" + "---|" * len(DRIVES)]
        for off in sorted(plan.quarters["chemical"]):
            lines.append(f"| {off:+d} | " + " | ".join(
                f"{plan.quarters[d.key][off]} · {_dv_text(d, plan.dv[d.key][off])}" for d in DRIVES) + " |")
        lines.append("")
    return lines


def plan_outputs(root: Path = ROOT) -> dict[Path, str]:
    plans, first, last = plan_all(root)
    transit_plans = plan_transit_all(root)
    legs = plan_legs(root)
    return {
        TRIGGERS_OUT: render_triggers(plans),
        VALUES_OUT: render_values(plans, first, last, transit_plans),
        LEGS_OUT: render_legs(legs),
        REPORT_OUT: render_report(plans, first, last, transit_plans) + "\n".join(render_legs_report(legs)) + "\n",
    }


def regenerate(mod_state=None, *, root: Path = ROOT, dry_run: bool = False) -> dict:
    """Post-load entry point (mod_state_server.POST_LOAD_REGENERATORS) and CLI body.

    Needs no mod state: the inputs are the orbital elements above and END_DATE.
    Writes a file only when its content changed; script files get one UTF-8 BOM.
    """
    changed = []
    for relative, text in plan_outputs(root).items():
        target = root / relative
        expected = text.encode("utf-8-sig" if relative.suffix == ".txt" else "utf-8")
        if not target.exists() or target.read_bytes() != expected:
            changed.append(str(relative))
            if not dry_run:
                target.write_bytes(expected)
    return {"changed": bool(changed), "changed_files": changed}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="report what would change; write nothing")
    mode.add_argument("--check", action="store_true", help="exit 1 if any output is stale")
    args = parser.parse_args()
    result = regenerate(dry_run=args.dry_run or args.check)
    verb = "stale" if args.check else "would write" if args.dry_run else "wrote"
    for path in result["changed_files"]:
        print(f"{verb}: {path}")
    if not result["changed"]:
        print("launch windows: current")
    if args.dry_run:
        legs = render_legs(plan_legs())
        print(f"{LEGS_OUT}: {legs.count(chr(10))} lines (keep it under about 29,000)")
    return int(args.check and result["changed"])


if __name__ == "__main__":
    raise SystemExit(main())
