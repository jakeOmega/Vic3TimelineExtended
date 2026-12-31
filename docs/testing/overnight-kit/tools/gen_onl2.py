import sys
B="\ufeff"
D="date=[TimeKeeper.GetCurrentDate.GetString]"
rules=" ".join(f"r{i}=[THIS.Var('te_io_u_{i}').GetValue|0]" for i in range(1,17))
eff=B+f'''# Overnight log, 2026-12-31 (test only): organizations a month, nuclear powers and unions a year.
te_onl2_orgs = {{
	global_var:te_io_store ?= {{
		if = {{
			limit = {{ has_variable_list = te_io_all }}
			every_in_list = {{
				variable = te_io_all
				limit = {{ has_variable = te_io_u_16 }}
				debug_log = "TE_ONL IO since=[THIS.Var('te_io_y0').GetValue|0] purpose=[THIS.Var('te_io_k').GetValue|0] members=[THIS.Var('te_io_n').GetValue|0] {rules} founder=[THIS.Var('te_io_f').GetCountry.GetTagName] {D}"
				if = {{
					limit = {{ has_variable = te_io_ch }}
					debug_log = "TE_ONL IOCH chair=[THIS.Var('te_io_ch').GetCountry.GetTagName] since=[THIS.Var('te_io_y0').GetValue|0] purpose=[THIS.Var('te_io_k').GetValue|0]"
				}}
				if = {{
					limit = {{ var:te_io_u_15 >= 2 has_variable = te_io_dp has_variable = te_io_dq }}
					debug_log = "TE_ONL IODUES since=[THIS.Var('te_io_y0').GetValue|0] purpose=[THIS.Var('te_io_k').GetValue|0] month=[THIS.Var('te_io_dp').GetValue|0] asked=[THIS.Var('te_io_dq').GetValue|2]"
				}}
				if = {{
					limit = {{ has_variable = te_io_fu }}
					debug_log = "TE_ONL IOFUND since=[THIS.Var('te_io_y0').GetValue|0] purpose=[THIS.Var('te_io_k').GetValue|0] fund=[THIS.Var('te_io_fu').GetValue|0]"
				}}
			}}
		}}
	}}
}}
te_onl2_union = {{
	if = {{
		limit = {{ te_is_major_union_power = {{ REGION = $REGION$ }} }}
		debug_log = "TE_ONL UN gate=candidate region=$REGION$ t=[THIS.GetCountry.GetTagName] y=[THIS.ScriptValue('te_aip_year')|0]"
''' 
for g in ("te_union_external_pressure","te_union_ai_outranked","te_union_ai_long_partners","te_union_bloc_aligned","te_union_no_internal_rivalry"):
    eff+=f'''		if = {{
			limit = {{ {g} = {{ REGION = $REGION$ }} }}
			debug_log = "TE_ONL UN gate={g[9:]} region=$REGION$ t=[THIS.GetCountry.GetTagName] y=[THIS.ScriptValue('te_aip_year')|0]"
		}}
'''
eff+='''	}
}
te_onl2_country = {
	if = {
		limit = { nd_stockpile >= 1 }
		debug_log = "TE_ONL NUC t=[THIS.GetCountry.GetTagName] y=[THIS.ScriptValue('te_aip_year')|0] warheads=[THIS.ScriptValue('nd_stockpile')|0] upkeep=[THIS.ScriptValue('nd_upkeep_weekly')|0] pct100=[THIS.ScriptValue('te_onl2_nuc_pct100')|0] income=[THIS.ScriptValue('te_aip_income')|0] net=[THIS.ScriptValue('te_onl_net')|0] debt=[THIS.ScriptValue('te_aip_debt_scaled')|2] default=[THIS.ScriptValue('te_onl_default')|0] gdp=[THIS.ScriptValue('te_aip_gdp')|0]"
	}
	if = {
		limit = { OR = { country_rank >= rank_value:major_power sr_has_space_program = yes } }
		debug_log = "TE_ONL SPACE t=[THIS.GetCountry.GetTagName] y=[THIS.ScriptValue('te_aip_year')|0] program=[THIS.ScriptValue('te_onl2_sp_program')|0] missiles=[THIS.ScriptValue('te_onl2_sp_tech')|0] trouble=[THIS.ScriptValue('te_onl2_sp_trouble')|0] demolished=[THIS.ScriptValue('te_onl2_sp_demol')|0] room=[THIS.ScriptValue('sr_ai_mission_room_earth_orbit')|0] spare=[THIS.ScriptValue('te_onl2_sp_spare')|0] suborbital=[THIS.ScriptValue('te_onl2_sp_sub')|0] orbital=[THIS.ScriptValue('te_onl2_sp_orb')|0] moon=[THIS.ScriptValue('te_onl2_sp_moon')|0]"
	}
	if = {
		limit = { country_rank >= rank_value:major_power }
'''
for r in "united_africa atlantic_union dar_al_islam east_african_federation east_asian_union united_europe intermarium latin_union south_american_union southeast_asian_union united_north_america west_african_federation".split():
    eff+=f"\t\tte_onl2_union = {{ REGION = {r} }}\n"
eff+="\t}\n}\n"
open("common/scripted_effects/te_onl2_effects.txt","w",encoding="utf-8").write(eff)
open("common/script_values/te_onl2_values.txt","w",encoding="utf-8").write(B+'''# Overnight log (test only). Upkeep in hundredths of a percent of GDP a year.
te_onl2_nuc_pct100 = {
	value = 0
	if = {
		limit = { gdp > 0 }
		value = nd_upkeep_weekly
		multiply = 520000
		divide = gdp
	}
}
te_onl2_sp_program = { value = 0 if = { limit = { sr_has_space_program = yes } value = 1 } }
te_onl2_sp_tech = { value = 0 if = { limit = { has_technology_researched = guided_missiles } value = 1 } }
te_onl2_sp_trouble = { value = 0 if = { limit = { sr_ai_space_budget_in_trouble = yes } value = 1 } }
te_onl2_sp_demol = { value = 0 if = { limit = { has_variable = sr_ai_program_demolished } value = 1 } }
te_onl2_sp_sub = { value = 0 if = { limit = { has_variable = sr_completed_suborbital } value = 1 } }
te_onl2_sp_orb = { value = 0 if = { limit = { has_variable = sr_completed_orbital } value = 1 } }
te_onl2_sp_moon = { value = 0 if = { limit = { has_variable = sr_completed_moon_landing } value = 1 } }
te_onl2_sp_spare = { value = net_fixed_income subtract = sr_mission_bill_earth_orbit }
''')
open("common/on_actions/te_onl2_on_actions.txt","w",encoding="utf-8").write(B+f'''# Overnight log (test only).
on_monthly_pulse = {{ on_actions = {{ te_onl2_monthly }} }}
te_onl2_monthly = {{
	effect = {{
		te_onl2_orgs = yes
		if = {{
			limit = {{ has_global_variable = nd_taboo }}
			debug_log = "TE_ONL TABOO taboo=[GetGlobalVariable('nd_taboo').GetValue|0] {D}"
		}}
	}}
}}
on_yearly_pulse_country = {{ on_actions = {{ te_onl2_yearly }} }}
te_onl2_yearly = {{
	trigger = {{ NOT = {{ is_country_type = decentralized }} }}
	effect = {{ te_onl2_country = yes }}
}}
on_country_formed = {{ on_actions = {{ te_onl2_formed }} }}
te_onl2_formed = {{
	effect = {{ debug_log = "TE_ONL FORMED t=[THIS.GetCountry.GetTagName] {D}" }}
}}
''')
