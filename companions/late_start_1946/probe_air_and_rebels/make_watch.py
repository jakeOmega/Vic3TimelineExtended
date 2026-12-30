"""Writes te_aww_watch, a test-only mod loaded last: monthly TE_AWW lines, and one staged war.

    python3 make_watch.py OUT_FOLDER

June 1, 1946: the Soviet Union attacks Turkey, with Britain on Turkey's side (they are allied in fact since 1939).
Nothing else is changed; whom the AI bombs, occupies and arms is its own choice.
"""
import json
import sys
from pathlib import Path

out = Path(sys.argv[1]) / "te_aww_watch"
DATE = "[TimeKeeper.GetCurrentDate.GetString]"
ME = "[THIS.GetCountry.GetTagName]"
STATE = "[THIS.GetState.GetName] owner=[THIS.GetState.GetOwner.GetTagName]"


def var(name, as_name=None):
    """A script value that reads a variable, 0 where it is missing."""
    values.append(f"te_aww_{as_name or name} = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_variable = {name} }}\n\t\tadd = var:{name}\n\t}}\n}}")
    return f"te_aww_{as_name or name}"


def show(scope, value, digits=1):
    return f"[THIS.Get{scope}.MakeScope.ScriptValue('{value}')|{digits}]"


values = []
C, S = "Country", "State"
for damage in ("ind", "rail", "city"):
    values.append(f"te_aww_sum_{damage} = {{\n\tvalue = 0\n\tevery_scope_state = {{\n\t\tlimit = {{ has_variable = te_aw_{damage} }}\n\t\tadd = var:te_aw_{damage}\n\t}}\n}}")
values.append("te_aww_bombed = {\n\tvalue = 0\n\tevery_scope_state = {\n\t\tlimit = { has_variable = te_aw_ind }\n\t\tadd = 1\n\t}\n}")
values.append("te_aww_occupied = { value = enemy_occupation }")
values.append("te_aww_gdp = {\n\tvalue = gdp\n\tdivide = 1000000\n}")

air = " ".join([f"bases={show(C, 'te_aw_levels', 0)}", f"wants_more={show(C, 'te_aw_ai_bases_wanted', 1)}", f"supplied={show(C, 'te_aw_supply_share', 2)}",
                *(f"{label}={show(C, var(v), d)}" for label, v, d in (
                    ("bombers", "te_aw_b", 2), ("interceptors", "te_aw_i", 2), ("industry", "te_aw_share_1", 0), ("railways", "te_aw_share_2", 0),
                    ("cities", "te_aw_share_3", 0), ("hits", "te_aw_hits", 0), ("lost", "te_aw_lost", 2), ("tech", "te_aw_tech", 2)))])
hurt = " ".join([f"states={show(C, 'te_aww_bombed', 0)}", *(f"{d}={show(C, f'te_aww_sum_{d}', 2)}" for d in ("ind", "rail", "city")),
                 f"dead={show(C, var('te_aw_dead'), 0)}", f"occupied={show(C, 'te_aww_occupied', 2)}", f"gdp={show(C, 'te_aww_gdp', 0)}"])
reb = " ".join(f"{label}={show(S, var(v), d)}" for label, v, d in (
    ("held", "te_reb_held", 1), ("months", "te_reb_months", 0), ("answer", "te_reb_answer", 0), ("abroad", "te_reb_abroad", 2)))
gar = f"{show(S, 'te_gar_levels', 0)} need={show(S, var('te_gar_need'), 1)} taken={show(S, var('te_ins_taken'), 0)}"
ins = f"level={show(S, var('te_ins_s'), 0)}"
posture = f"posture={show(C, var('te_ins_posture'), 0)} burden={show(C, var('te_ins_burden'), 2)}"

effects = f'''# Test only
te_aww_month = {{
	every_country = {{
		limit = {{
			has_variable = te_aw_b
			OR = {{
				is_at_war = yes
				te_aww_quarter = yes
			}}
		}}
		debug_log = "TE_AWW air {DATE} | {ME} {air}"
		if = {{
			limit = {{ exists = var:te_aw_enemy }}
			var:te_aw_enemy = {{ debug_log = "TE_AWW aims_at {ME}" }}
		}}
	}}
	every_country = {{
		limit = {{
			OR = {{
				any_scope_state = {{ has_variable = te_aw_ind }}
				has_variable = te_aww_watched
			}}
		}}
		debug_log = "TE_AWW hurt {DATE} | {ME} {hurt}"
	}}
	every_state = {{
		limit = {{ has_variable = te_reb_held }}
		debug_log = "TE_AWW reb {DATE} | {STATE} {reb}"
	}}
	every_state = {{
		limit = {{ has_variable = te_ins_s }}
		debug_log = "TE_AWW resistance {DATE} | {STATE} {ins}"
	}}
	every_country = {{
		limit = {{ has_variable = te_ins_posture }}
		debug_log = "TE_AWW occupier {DATE} | {ME} {posture}"
	}}
	every_country = {{
		limit = {{ exists = var:te_px_client }}
		debug_log = "TE_AWW arms {DATE} | {ME} months={show(C, var('te_px_months'), 0)}"
		var:te_px_client = {{ debug_log = "TE_AWW arms_to {ME}" }}
	}}
	every_country = {{
		limit = {{ exists = var:te_px_rb_against }}
		debug_log = "TE_AWW arms_rebels {DATE} | {ME} months={show(C, var('te_px_rb_months'), 0)}"
		var:te_px_rb_against = {{ debug_log = "TE_AWW arms_rebels_against {ME}" }}
	}}
}}

# Every organization's members each quarter, and every month who fights the staged war and on which side
te_aww_orgs = {{
	if = {{
		limit = {{
			te_aww_quarter = yes
			has_global_variable = te_io_store
			global_var:te_io_store = {{ has_variable_list = te_io_all }}
		}}
		global_var:te_io_store = {{
			every_in_list = {{
				variable = te_io_all
				debug_log = "TE_AWW org {DATE} | founder=[THIS.Var('te_io_f').GetCountry.GetNameNoFormatting] purpose=[THIS.Var('te_io_k').GetValue|0] basis=[THIS.Var('te_io_b').GetValue|0] name=[THIS.Var('te_io_nm').GetValue|0] members=[THIS.Var('te_io_n').GetValue|0]"
				every_in_list = {{
					variable = te_io_m
					debug_log = "TE_AWW org_member {ME}"
				}}
			}}
		}}
	}}
	c:RUS ?= {{
		if = {{
			limit = {{ has_war_with = c:TUR }}
			every_enemy_in_war = {{ debug_log = "TE_AWW war_enemy {DATE} | {ME}" }}
			every_cobelligerent_in_war = {{ debug_log = "TE_AWW war_beside_russia {DATE} | {ME}" }}
		}}
	}}
}}

# From July 1947 the defenders lose heart, so that the war ends in the conquest of Kars and Erzurum; in September it is
# settled for Russia if the engine hasn't by then. After it: is the air war's entry closed, and what do the taken states get?
te_aww_end = {{
	c:RUS ?= {{
		if = {{
			limit = {{
				has_war_with = c:TUR
				game_date >= 1947.9.1
			}}
			debug_log = "TE_AWW end_forced {DATE}"
			random_diplomatic_play = {{
				limit = {{
					is_diplomatic_play_type = dp_humiliation
					initiator ?= c:RUS
					target ?= c:TUR
				}}
				resolve_play_for = initiator
			}}
		}}
		else_if = {{
			limit = {{
				has_war_with = c:TUR
				game_date >= 1947.7.1
			}}
			debug_log = "TE_AWW end_pushed {DATE}"
			every_scope_war = {{
				limit = {{ is_war_participant = c:TUR }}
				add_war_war_support = {{ target = c:TUR value = -200 }}
				if = {{
					limit = {{ is_war_participant = c:GBR }}
					add_war_war_support = {{ target = c:GBR value = -200 }}
				}}
			}}
		}}
		else_if = {{
			limit = {{
				has_global_variable = te_aww_staged
				NOT = {{ has_war_with = c:TUR }}
			}}
			debug_log = "TE_AWW peace {DATE}"
			every_country = {{
				limit = {{ has_variable = te_aww_watched }}
				if = {{
					limit = {{ has_journal_entry = je_te_air_war }}
					debug_log = "TE_AWW peace_entry_open {ME}"
				}}
				else = {{ debug_log = "TE_AWW peace_entry_closed {ME}" }}
			}}
			s:STATE_KARS = {{
				every_scope_state = {{ debug_log = "TE_AWW peace_state {STATE} garrison={gar}" }}
			}}
			s:STATE_ERZURUM = {{
				every_scope_state = {{ debug_log = "TE_AWW peace_state {STATE} garrison={gar}" }}
			}}
		}}
	}}
}}

te_aww_stage = {{
	c:RUS ?= {{
		if = {{
			limit = {{
				exists = c:TUR
				exists = c:GBR
				NOT = {{ has_war_with = c:TUR }}
			}}
			set_variable = te_aww_watched
			c:TUR = {{ set_variable = te_aww_watched }}
			c:GBR = {{ set_variable = te_aww_watched }}
			if = {{
				limit = {{ has_truce_with = c:TUR }}
				end_truce = c:TUR
			}}
			change_relations = {{ country = c:TUR value = -80 }}
			create_diplomatic_play = {{
				target_country = c:TUR
				type = dp_humiliation
			}}
			debug_log = "TE_AWW staged_play {DATE}"
			trigger_event = {{ id = te_aww.1 days = 1 }}
		}}
		else = {{
			debug_log = "TE_AWW stage_failed {DATE}"
		}}
	}}
}}
'''

events = f'''# Test only
namespace = te_aww

# The day after the staged play opens, Britain joins Turkey and it is a war
te_aww.1 = {{
	type = country_event
	hidden = yes
	immediate = {{
		every_diplomatic_play = {{
			limit = {{
				initiator ?= ROOT
				target ?= c:TUR
				is_diplomatic_play_type = dp_humiliation
				is_war = no
			}}
			if = {{
				limit = {{
					NOT = {{
						any_scope_play_involved = {{ this = c:GBR }}
					}}
				}}
				add_target_backers = {{ c:GBR }}
			}}
			add_war_goal = {{
				holder = c:GBR
				type = humiliation
				target_country = ROOT
			}}
			add_war_goal = {{
				holder = ROOT
				type = conquer_state
				primary_demand = yes
				target_state = s:STATE_KARS.region_state:TUR
			}}
			add_war_goal = {{
				holder = ROOT
				type = conquer_state
				primary_demand = yes
				target_state = s:STATE_ERZURUM.region_state:TUR
			}}
			set_war = yes
		}}
		trigger_event = {{ id = te_aww.2 days = 3 }}
	}}
}}

te_aww.2 = {{
	type = country_event
	hidden = yes
	immediate = {{
		if = {{
			limit = {{ has_war_with = c:TUR }}
			debug_log = "TE_AWW staged_war OK {DATE}"
			every_enemy_in_war = {{ debug_log = "TE_AWW staged_war enemy {ME}" }}
			every_cobelligerent_in_war = {{ debug_log = "TE_AWW staged_war with {ME}" }}
		}}
		else = {{ debug_log = "TE_AWW staged_war FAILED {DATE}" }}
	}}
}}
'''

quarters = "\n".join(f"\t\tAND = {{ game_date >= {y}.{m}.1 game_date < {y}.{m + 1}.1 }}" for y in (1946, 1947, 1948) for m in (1, 2, 4, 7, 10))
files = {
    "common/on_actions/zz_te_aww_on_actions.txt": '''# Test only
on_monthly_pulse = {
	on_actions = { te_aww_log te_aww_war }
}

te_aww_log = {
	effect = {
		te_aww_month = yes
		te_aww_orgs = yes
		te_aww_end = yes
	}
}

te_aww_war = {
	trigger = {
		game_date >= 1946.6.1
		NOT = { has_global_variable = te_aww_staged }
	}
	effect = {
		set_global_variable = te_aww_staged
		te_aww_stage = yes
	}
}
''',
    "common/scripted_effects/te_aww_effects.txt": effects,
    "common/scripted_triggers/te_aww_triggers.txt": f"# Test only\nte_aww_quarter = {{\n\tOR = {{\n{quarters}\n\t}}\n}}\n",
    "common/script_values/te_aww_values.txt": "# Test only\n" + "\n".join(dict.fromkeys(values)) + "\n",
    "events/te_aww_events.txt": events,
}
for path, text in files.items():
    p = out / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"\xef\xbb\xbf" + text.encode())
meta = out / ".metadata" / "metadata.json"
meta.parent.mkdir(exist_ok=True)
meta.write_text(json.dumps({"name": "TE 1946 air war and rebels watcher (test)", "id": "", "version": "0.0.1", "supported_game_version": "1.15.3",
                            "short_description": "Test only. Writes log lines and starts one war in June 1946.", "tags": ["Historical"],
                            "relationships": [], "game_custom_data": {"multiplayer_synchronized": True}}, indent=1))
print("wrote", out)
