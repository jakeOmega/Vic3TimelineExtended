# Per-good snippet templates

Copy-paste-and-substitute templates for the verbose per-good blocks. Replace:
- `<GOOD>` → lowercase good ID (e.g. `small_arms`, `gold`)
- `<GOOD_DISPLAY>` → prose form (e.g. `Small Arms`, `Gold`)
- `<TECH>` → gating tech ID (e.g. `military_aviation`) — or use `always = yes` if the good is always available

The templates assume tab indentation. Existing entries in the source files are the ground truth — when in doubt, grep for an existing good's name to see exact spacing.

> **Since the reserve inventory widget landed**, a good no longer needs a scripted progress bar, a pair of scripted buttons or a journal-entry status line. It needs an unlock trigger, a scripted GUI, a widget row and two custom-loc blocks instead. The numbering below matches the table in `SKILL.md`.

---

## File 5: `common/script_values/st_res_script_values.txt`

Append the main section after the existing `--- TANKS ---` section (or whichever section is currently last). Then add `_fill_pct` and `_last_net` at the bottom alongside their siblings.

### Main section (11 values)

`_annual_decay_rate` is the single derivation site for the good's decay: the weekly bookkeeping divides it by 52, and the widget row's *Decay: X%/yr* cell shows it as-is. It reads only a modifier, so it needs no `has_variable` guard.

```
# --- <GOOD_DISPLAY upper> ---
st_res_<GOOD>_annual_decay_rate = {
	value = 0
	add = modifier:country_st_res_<GOOD>_decay_add
	min = 0
}

st_res_<GOOD>_decay_rate = {
	value = st_res_<GOOD>_annual_decay_rate
	divide = 52 # convert from per-year to per-week decay
	max = 1
}

st_res_<GOOD>_weekly_decay = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_stored }
		value = var:st_res_<GOOD>_stored
		multiply = st_res_<GOOD>_decay_rate
	}
}

# Decay-add must stay INSIDE the workforce gate: an undermanned hub cannot
# auto-replenish decay loss, and pulling it out would make weekly_delta read 0
# while the stockpile is actually shrinking.
st_res_<GOOD>_actual_rate = {
	value = 0
	if = {
		limit = {
			has_variable = st_res_hub_workforce_cached
			var:st_res_hub_workforce_cached > 0.99
			has_variable = st_res_<GOOD>_rate
		}
		add = var:st_res_<GOOD>_rate
		add = st_res_<GOOD>_weekly_decay
	}
}

st_res_<GOOD>_actual_rate_base_applied = {
	value = st_res_<GOOD>_actual_rate
	min = {
		value = 0
		subtract = st_res_weekly_base_rate_cap
	}
	max = st_res_weekly_base_rate_cap
}

st_res_<GOOD>_weekly_delta = {
	value = 0
	add = st_res_<GOOD>_actual_rate_base_applied
	subtract = st_res_<GOOD>_weekly_decay
}

st_res_<GOOD>_capacity = {
	value = 0
	add = modifier:country_st_res_<GOOD>_capacity_add
}

st_res_<GOOD>_good_mult = {
	value = 0
	if = {
		limit = {
			has_variable = st_res_<GOOD>_stored
			st_res_<GOOD>_actual_rate_base_applied > 0
		}
		add = st_res_<GOOD>_actual_rate_base_applied
	}
	else_if = {
		limit = { has_variable = st_res_<GOOD>_stored }
		subtract = st_res_<GOOD>_actual_rate_base_applied
	}
	divide = st_res_throughput_factor
	subtract = 1  # compensate for PM base 1-unit (see grain block for rationale)
}

# Bounds for the rate clamp in st_res_clamp_stockpiles_effect — pure storage room.
# Decay is already netted out in weekly_delta; subtracting it again here would pull
# the rate variable below zero at full capacity and silently flip Status to "Withdrawing".
st_res_<GOOD>_max_withdrawable = {
	value = 0
	add = var:st_res_<GOOD>_stored
	multiply = -1
}

st_res_<GOOD>_max_storable = {
	value = 0
	add = st_res_<GOOD>_capacity
	subtract = var:st_res_<GOOD>_stored
}

st_res_<GOOD>_sale_profit = {
	value = 0
	if = {
		limit = {
			has_variable = st_res_<GOOD>_stored
			st_res_<GOOD>_actual_rate_base_applied < 0
		}
		subtract = st_res_<GOOD>_actual_rate_base_applied
		g:<GOOD> = {
			multiply = base_price
		}
		multiply = {
			value = 1
			add = this.market.mg:<GOOD>.market_goods_pricier
		}
	}
}
```

### Widget accessors (two more, in their own sibling groups near the bottom)

**Both MUST be `has_variable`-guarded.** The inventory widget evaluates them every frame, including on a save made before the good existed; an unguarded `var:` read there raises script-system errors.

```
st_res_<GOOD>_fill_pct = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_stored }
		value = var:st_res_<GOOD>_stored
		divide = {
			value = st_res_<GOOD>_capacity
			min = 1
		}
		multiply = 100
	}
}
```

```
st_res_<GOOD>_last_net = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_last_delta }
		value = var:st_res_<GOOD>_last_delta
	}
}
```

### Panel display values (four more, in the "Panel display values" group after the accessors)

Display only: the row's status icon, its policy icon and the two markers on its fill bar. No script reads them. **Guard every read**, for the same every-frame reason as the accessors. `_disp_target` and `_disp_floor` must use the same policy codes the evaluator does (target while the policy can buy, 1, 3 and 4; protected while it can sell, 2, 3 and 4), and sit at the bar's ends (100 / 0) otherwise, where the widget hides the marker. `_disp_status` must group `st_res_<GOOD>_last_status` exactly as the good's `st_res_<GOOD>_mode_text` custom loc does (1 and 3 Storing, 2 and 4 Withdrawing, 5 and up Blocked, else Idle). `test_strategic_reserve_layout.py` checks all four.

```
st_res_<GOOD>_disp_status = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_last_status }
		if = {
			limit = {
				OR = {
					var:st_res_<GOOD>_last_status = 1
					var:st_res_<GOOD>_last_status = 3
				}
			}
			value = 1
		}
		else_if = {
			limit = {
				OR = {
					var:st_res_<GOOD>_last_status = 2
					var:st_res_<GOOD>_last_status = 4
				}
			}
			value = 2
		}
		else_if = {
			limit = { var:st_res_<GOOD>_last_status >= 5 }
			value = 3
		}
	}
}
```

```
st_res_<GOOD>_disp_policy = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_policy }
		value = var:st_res_<GOOD>_policy
	}
}
```

```
st_res_<GOOD>_disp_target = {
	value = 100
	if = {
		limit = {
			has_variable = st_res_<GOOD>_policy
			has_variable = st_res_<GOOD>_ceil_pct
			OR = {
				var:st_res_<GOOD>_policy = 1
				var:st_res_<GOOD>_policy = 3
				var:st_res_<GOOD>_policy = 4
			}
		}
		value = var:st_res_<GOOD>_ceil_pct
	}
}
st_res_<GOOD>_disp_floor = {
	value = 0
	if = {
		limit = {
			has_variable = st_res_<GOOD>_policy
			has_variable = st_res_<GOOD>_floor_pct
			OR = {
				var:st_res_<GOOD>_policy = 2
				var:st_res_<GOOD>_policy = 3
				var:st_res_<GOOD>_policy = 4
			}
		}
		value = var:st_res_<GOOD>_floor_pct
	}
}
```

---

### Reserve-policy values (ten more, appended after the main section)

These back the price-triggered policies. `_price_rel` is the signed premium against base price on the country's own market; do **not** collapse it into a bare `market_goods_pricier` read — the double `min = 0` construction is what keeps it correct whether the engine clamps `pricier`/`cheaper` at zero or returns them as signed mirrors. `_price_signal` is what the evaluator and the widget actually read: the running average kept by `st_res_policy_track_price_effect`, falling back to the live price until the first weekly tick seeds it. The four `_limit` values exist because a Paradox trigger needs a `var:` on its left side, so the sgui cannot compare a gap script value to a constant directly. `_policy_budget_max` is per-good because the budget stepper's ceiling is priced in that good: a full week at the shared flow ceiling, decay replacement included, at today's price.

```
# --- <GOOD_DISPLAY upper> ---
st_res_<GOOD>_price_up = {
	value = 0
	market = {
		mg:<GOOD> = {
			add = market_goods_pricier
		}
	}
	min = 0
}

st_res_<GOOD>_price_down = {
	value = 0
	market = {
		mg:<GOOD> = {
			add = market_goods_cheaper
		}
	}
	min = 0
}

# Signed premium against base price, as a fraction (+0.20 = 20% above base).
st_res_<GOOD>_price_rel = {
	value = st_res_<GOOD>_price_up
	subtract = st_res_<GOOD>_price_down
}

# The price signal the policies act on, in percentage points: the running
# average, or the live price until the first weekly tick has seeded it.
# `has_variable`-guarded because the inventory widget reads it every frame.
st_res_<GOOD>_price_signal = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_price_avg }
		add = var:st_res_<GOOD>_price_avg
	}
	else = {
		add = st_res_<GOOD>_price_rel
		multiply = 100
	}
}

# Current market price of one unit, in GBP. `min = 1` keeps the budget division safe.
st_res_<GOOD>_unit_price = {
	value = 1
	g:<GOOD> = {
		multiply = base_price
	}
	multiply = {
		value = 1
		add = st_res_<GOOD>_price_rel
	}
	min = 1
}

st_res_<GOOD>_policy_buy_up_limit = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_sell_thr }
		add = var:st_res_<GOOD>_sell_thr
	}
	subtract = st_res_policy_min_gap
	subtract = st_res_policy_thr_step
}

st_res_<GOOD>_policy_sell_down_limit = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_buy_thr }
		add = var:st_res_<GOOD>_buy_thr
	}
	add = st_res_policy_min_gap
	add = st_res_policy_thr_step
}

st_res_<GOOD>_policy_floor_up_limit = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_ceil_pct }
		add = var:st_res_<GOOD>_ceil_pct
	}
	subtract = st_res_policy_stock_min_gap
	subtract = st_res_policy_pct_step
}

st_res_<GOOD>_policy_ceil_down_limit = {
	value = 0
	if = {
		limit = { has_variable = st_res_<GOOD>_floor_pct }
		add = var:st_res_<GOOD>_floor_pct
	}
	add = st_res_policy_stock_min_gap
	add = st_res_policy_pct_step
}

st_res_<GOOD>_policy_budget_max = {
	value = st_res_policy_flow_max
	add = st_res_<GOOD>_weekly_decay
	multiply = st_res_<GOOD>_unit_price
	divide = st_res_policy_budget_step
	ceiling = yes
	multiply = st_res_policy_budget_step
	min = st_res_policy_budget_max_base
}
```

The shared `st_res_policy_*` constants at the bottom of the file are **not** per-good — don't touch them when adding a good.

### The panel's second pass (three more values and two list entries, 2026-10-27)

At the very end of the file, in the group headed "The panel's second pass": the
good's `st_res_<GOOD>_purchase_cost` (copy grain's) and one `add` line for it in
`st_res_total_purchase_cost`; `st_res_<GOOD>_rate_after_up` and
`st_res_<GOOD>_rate_after_down` (copy grain's pair); and one `if` branch in each
of `st_res_disp_full_count` (status 5) and `st_res_disp_empty_count` (status 6).
`test_strategic_reserve_layout.py` (`RateButtonTest`, `OverviewCellsTest`)
fails if a good is missing from any of them.

---

## File 6: `common/scripted_triggers/st_res_triggers.txt` (unlock trigger)

The single source of truth for "is this good available yet". The scripted GUI reads it and the widget row's visibility flows from there — **never duplicate the tech condition anywhere else.**

```
st_res_<GOOD>_unlocked_trigger = {
	has_technology_researched = <TECH>
}
```

No tech gate:

```
st_res_<GOOD>_unlocked_trigger = {
	always = yes
}
```

Also add the good's line to `st_res_reserve_filling_up` further down the same file, the silo's AI storage signal:

```
		st_res_<GOOD>_fill_pct >= 75
```

---

## File 7: `common/scripted_effects/st_res_effects.txt`

Most of the per-good work is now one line added to an existing `$GOOD$`-parameterized list. Only the wrapper effects are genuinely new.

### 7a. Add one line to each per-good call list

```
	st_res_init_good_effect          = { GOOD = <GOOD> }  # in st_res_init_effect
	st_res_reset_good_vars_effect    = { GOOD = <GOOD> }  # in st_res_reset_vars_effect
	st_res_startup_good_setup_effect = { GOOD = <GOOD> }  # in st_res_rebuild_hub_flow_modifiers_effect (country half)
	st_res_refresh_preset_magnitudes_effect = { GOOD = <GOOD> }  # in st_res_weekly_update_effect (hub branch, BEFORE the apply loop)
	st_res_apply_weekly_good_effect  = { GOOD = <GOOD> }  # in st_res_weekly_update_effect (hub branch)
	st_res_policy_tick_good_effect = { GOOD = <GOOD> }  # in st_res_weekly_update_effect (hub branch, AFTER the apply loop)
	st_res_mark_good_no_hub_effect   = { GOOD = <GOOD> }  # in st_res_weekly_update_effect (else branch)
	st_res_policy_tick_good_effect = { GOOD = <GOOD> }  # in st_res_weekly_update_effect (else branch too — see below)
	st_res_set_good_status_effect    = { GOOD = <GOOD> }  # at the END of st_res_refresh_hub_flow_effect
	st_res_switch_to_manual_base     = { GOOD = <GOOD> }  # in st_res_reset_rates_effect
	st_res_bulk_policy_good_base     = { GOOD = <GOOD> POLICY = 3 PRESET = standard }  # in st_res_all_goods_stabilize_effect
	st_res_bulk_manual_good_base     = { GOOD = <GOOD> }  # in st_res_all_goods_manual_effect
	st_res_ai_seed_good_effect       = { GOOD = <GOOD> POLICY = 3 }  # in st_res_ai_seed_policies_effect; every good is on Stabilize Prices
```

War materiel only (the set `MILITARY` in `test_strategic_reserve_policies.py` pins):

```
	st_res_bulk_policy_good_base = { GOOD = <GOOD> POLICY = 4 PRESET = stockpile }  # in st_res_military_goods_stockpile_effect
	st_res_set_good_policy_base  = { GOOD = <GOOD> POLICY = 4 PRESET = stockpile }  # in st_res_ai_review_policies_effect, stockpile branch
	st_res_set_good_policy_base  = { GOOD = <GOOD> POLICY = 3 PRESET = conservative }  # in st_res_ai_review_policies_effect, stabilize branch
```

`st_res_policy_tick_good_effect` goes in **both** branches of the weekly pulse. That is not redundancy: it advances the good's running price average and then runs `st_res_policy_evaluate_good_effect`, the single derivation site for `st_res_<GOOD>_policy_status`, whose no-hub branch is what writes status 9. Drop the else-branch call and a policy's explanation goes stale the moment the hub is destroyed. Never call the tick from a click path — the price average must advance once a week, not once per click.

Its position in the hub branch matters too — after `st_res_apply_weekly_good_effect` (so last week's movement is booked first) and before the shared `st_res_refresh_hub_flow_effect` / `st_res_clamp_stockpiles_effect` tail (so the rate it picks is the one the hub trades on next week). The tail still runs **once**, not once per good.

`st_res_ai_seed_good_effect` takes `3` (Stabilize Prices) for every good. War materiel then moves to Stockpile through the weekly review (`st_res_ai_review_policies_effect`) while the AI's treasury allows, which is why a military good goes in its two branches and in the player's **Military: Stockpile** effect too.

The twelve per-good policy settings need **no** new init code — `st_res_init_good_effect` seeds them behind its two `has_variable` guards, and `st_res_reset_good_vars_effect` resets them (and removes the running price average so it re-seeds from the live price), all already `$GOOD$`-parameterized.

Inside the `random_scope_building = { limit = { is_building_type = building_strategic_reserve_hub } … }` block of `st_res_rebuild_hub_flow_modifiers_effect`:

```
			st_res_rebuild_good_flow_modifiers_effect = { GOOD = <GOOD> }
```

### 7b. Extend `st_res_clamp_stockpiles_effect` (one stored clamp + two rate clamps)

```
	clamp_variable = { name = st_res_<GOOD>_stored min = 0 max = st_res_<GOOD>_capacity }
```

```
	clamp_variable = { name = st_res_<GOOD>_rate min = st_res_neg_weekly_base_rate_cap max = st_res_weekly_base_rate_cap }
	clamp_variable = { name = st_res_<GOOD>_rate min = st_res_<GOOD>_max_withdrawable max = st_res_<GOOD>_max_storable }
```

### 7c. Extend `st_res_reset_rates_effect`

```
	set_variable = { name = st_res_<GOOD>_rate value = 0 }
```

### 7d. Extend `st_res_refresh_hub_flow_effect` (the cached actual-rate writes)

Must come **before** the `st_res_set_good_status_effect` calls — the status derivation reads this cached value to detect flow-cap clipping.

```
	set_variable = { name = st_res_<GOOD>_actual_rate_cached value = st_res_<GOOD>_actual_rate }
```

### 7e. Extend `st_res_apply_sell_profit_effect`

```
	change_variable = { name = st_res_sell_profit add = st_res_<GOOD>_sale_profit }
```

### 7f. No wrapper effects

A good gets no effects of its own: the hub rebuild (above) calls `st_res_rebuild_good_flow_modifiers_effect = { GOOD = <GOOD> }` and the row controls (File 8) call `st_res_increase_rate_base`, `st_res_decrease_rate_base` and `st_res_stop_rate_base` with `GOOD = <GOOD>`. Don't add a per-good wrapper around them: it would be a second name for one call, and each effect counts against the line at which a player's game stops loading (`docs/guides/scripting_best_practices.md`, "The Game Hangs on Load Once Vanilla and Its Mods Define About 8,190 Scripted Effects (1.15.2 and 1.15.3)").

### 7g. The good's history series (`common/scripted_effects/te_history_strategic_reserve_effects.txt`)

One block in `te_history_record_strategic_reserve_samples`, after the other goods', gated on the good's unlock trigger like them. It records the good's fill (0–100) once a month from the journal entry's `on_monthly_pulse`, for the chart in its expanded row.

```
		if = {
			limit = { st_res_<GOOD>_unlocked_trigger = yes }
			te_history_record_sample = { METRIC = st_res_<GOOD> VALUE = st_res_<GOOD>_fill_pct }
		}
```

---

## File 8: `common/scripted_guis/st_res_scripted_gui.txt`

One scripted GUI per good. The three row controls share it and pass the action in a `dir` saved scope. **The `dir` mapping is an implicit contract with the widget — `0` decrease, `1` stop, `2` increase.** Player-only, matching the `ai_chance = { value = 0 }` that every Strategic Reserve button has always carried.

The `custom_tooltip` texts are phrased as **conditions**, not complaints: `ScriptedGui.IsValidTooltip` renders them with a tick when valid and a cross when not.

```
st_res_adjust_<GOOD>_sgui = {
	scope = country
	saved_scopes = { dir }

	is_shown = {
		has_journal_entry = je_strategic_reserve
		st_res_<GOOD>_unlocked_trigger = yes
	}

	ai_is_valid = {
		always = no
	}

	is_valid = {
		trigger_if = {
			limit = { scope:dir = 0 }
			custom_tooltip = {
				text = "st_res_rate_adjustment_possible"
				var:st_res_<GOOD>_rate > st_res_<GOOD>_max_withdrawable
				var:st_res_<GOOD>_rate > st_res_neg_weekly_base_rate_cap
			}
		}
		trigger_else_if = {
			limit = { scope:dir = 2 }
			custom_tooltip = {
				text = "st_res_rate_adjustment_possible"
				var:st_res_<GOOD>_rate < st_res_<GOOD>_max_storable
				var:st_res_<GOOD>_rate < st_res_weekly_base_rate_cap
			}
		}
		trigger_else = {
			custom_tooltip = {
				text = "st_res_rate_stop_possible"
				NOT = { var:st_res_<GOOD>_rate = 0 }
			}
		}
	}

	effect = {
		if = {
			limit = { scope:dir = 0 }
			st_res_decrease_rate_base = { GOOD = <GOOD> }
		}
		else_if = {
			limit = { scope:dir = 2 }
			st_res_increase_rate_base = { GOOD = <GOOD> }
		}
		else = {
			st_res_stop_rate_base = { GOOD = <GOOD> }
		}
	}
}
```

---

### The policy scripted GUI (second sgui per good)

A good also needs an `st_res_policy_<GOOD>_sgui`, in the lower half of the same file. It is long but entirely mechanical: **copy the `st_res_policy_grain_sgui` block and replace every `grain` with `<GOOD>`.** Nothing else changes — the op codes are identical for every good, and the file header carries the op-code table.

Its `is_shown` ends with `st_res_policy_op_in_force = { GOOD = <GOOD> }` under `exists = scope:op`, which draws the policy and preset in force in the selected look; the copy carries it. Then add the good's two `if` blocks to `st_res_ov_held_sgui` at the end of the file (status 5, `st_res_ov_held_<GOOD>_full`; status 6, `_empty`).

Do not hand-write it from the table; the `is_valid` chain has twenty-four branches and the relative-bound branches (ops 21, 22, 27, 28) reference that good's `_policy_*_limit` script values and the budget branches (ops 31, 51, 71 in `is_valid`; 30/31, 50/51, 70/71 in `effect`) its `_policy_budget_max`, which is exactly where a hand copy goes wrong.

---

## File 9: `common/customizable_localization/st_res_custom_loc.txt`

Two blocks per good, **both driven by `st_res_<GOOD>_last_status`** (written by `st_res_set_good_status_effect`). Never re-derive the state from rates or stockpiles here — that is exactly what makes the label and the bookkeeping drift apart.

Status codes: `0` Idle, `1` Storing, `2` Withdrawing, `3` Storing (flow-capped), `4` Withdrawing (flow-capped), `5` Full, `6` Empty, `7` Understaffed, `8` No hub.

Every branch is `has_variable`-guarded: customizable localization is evaluated for countries that never opened the journal entry.

```
st_res_<GOOD>_mode_text = {
	type = country
	random_valid = no

	text = {
		trigger = {
			has_variable = st_res_<GOOD>_last_status
			OR = {
				var:st_res_<GOOD>_last_status = 1
				var:st_res_<GOOD>_last_status = 3
			}
		}
		localization_key = st_res_mode_storing
	}
	text = {
		trigger = {
			has_variable = st_res_<GOOD>_last_status
			OR = {
				var:st_res_<GOOD>_last_status = 2
				var:st_res_<GOOD>_last_status = 4
			}
		}
		localization_key = st_res_mode_withdrawing
	}
	text = {
		trigger = {
			has_variable = st_res_<GOOD>_last_status
			var:st_res_<GOOD>_last_status >= 5
		}
		localization_key = st_res_mode_blocked
	}
	text = {
		trigger = { always = yes }
		localization_key = st_res_mode_idle
	}
}
```

```
st_res_<GOOD>_reason_text = {
	type = country
	random_valid = no

	text = {
		trigger = {
			has_variable = st_res_<GOOD>_last_status
			var:st_res_<GOOD>_last_status = 8
		}
		localization_key = st_res_reason_no_hub
	}
	# … repeat one block per code, highest first:
	#   7 -> st_res_reason_unstaffed          3 -> st_res_reason_cap_store
	#   6 -> st_res_reason_empty              2 -> st_res_reason_on_target_withdraw
	#   5 -> st_res_reason_full               1 -> st_res_reason_on_target_store
	#   4 -> st_res_reason_cap_withdraw
	text = {
		trigger = { always = yes }
		localization_key = st_res_reason_idle
	}
}
```

The nine `st_res_reason_*` and four `st_res_mode_*` keys are **shared across all goods** — they already exist, don't add new ones.

---

### Policy custom loc (two more blocks)

`st_res_<GOOD>_policy_text` (5 branches on `st_res_<GOOD>_policy`) and `st_res_<GOOD>_policy_reason_text` (11 branches on `st_res_<GOOD>_policy_status`). Copy the grain pair and swap the good name; every branch keeps its `has_variable` guard for the same reason the existing pair does. The `localization_key` values are shared across goods — no new loc keys are needed for these two.

---

## File 10: `gui/journal_entry_widgets/strategic_reserve_widget.gui`

One `te_st_res_good_row` instance, added inside the `te_st_res_sec_inventory` type after the other goods' rows, in the order of `st_res_triggers.txt`. **Copy an existing good's row and swap the good's name; nothing else changes.** `test_strategic_reserve_layout.py` fails if any row differs from the first beyond the good's name, if the rows are out of order, or if a row reads a script value, scripted GUI or loc key that does not exist. No `type` needs to change: the three rate buttons read the inherited `ScriptedGui` datacontext, and the policy panel's op codes are the same for every good.

```
	te_st_res_good_row = {
		datacontext = "[GetScriptedGui('st_res_adjust_<GOOD>_sgui')]"
		visible = "[ScriptedGui.IsShown( GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( 'dir', MakeScopeValue( '(CFixedPoint)1' ) ).End )]"

		blockoverride "row_toggle" {
			onclick = "[GetVariableSystem.Toggle('st_res_row_<GOOD>_open')]"
			tooltip = "st_res_row_collapse_tooltip"
		}
		blockoverride "row_open" {
			visible = "[GetVariableSystem.Exists('st_res_row_<GOOD>_open')]"
		}
		blockoverride "row_closed" {
			visible = "[Not(GetVariableSystem.Exists('st_res_row_<GOOD>_open'))]"
		}
		blockoverride "row_name" { text = "st_res_row_<GOOD>_name" }
		blockoverride "row_stock_tooltip" { tooltip = "st_res_row_<GOOD>_stock_tt" }
		blockoverride "row_status" { tooltip = "st_res_row_<GOOD>_status" }
		blockoverride "row_status_idle" {
			visible = "[EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_disp_status'), '(CFixedPoint)0' )]"
		}
		blockoverride "row_status_storing" {
			visible = "[EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_disp_status'), '(CFixedPoint)1' )]"
		}
		blockoverride "row_status_withdrawing" {
			visible = "[EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_disp_status'), '(CFixedPoint)2' )]"
		}
		blockoverride "row_status_blocked" {
			visible = "[EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_disp_status'), '(CFixedPoint)3' )]"
		}
		blockoverride "row_fill" {
			value = "[FixedPointToFloat( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_fill_pct') )]"
		}
		blockoverride "row_target_marker" {
			visible = "[LessThan_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_disp_target'), '(CFixedPoint)100' )]"
			value = "[FixedPointToFloat( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_disp_target') )]"
		}
		blockoverride "row_floor_marker" {
			visible = "[GreaterThan_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_disp_floor'), '(CFixedPoint)0' )]"
			value = "[FixedPointToFloat( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_disp_floor') )]"
		}
		blockoverride "row_auto" {
			visible = "[GreaterThan_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_disp_policy'), '(CFixedPoint)0' )]"
		}
		blockoverride "row_auto_tooltip" { tooltip = "st_res_row_<GOOD>_auto_tooltip" }
		blockoverride "row_rate_short" { text = "st_res_row_<GOOD>_rate_short" }
		blockoverride "row_stored" { text = "st_res_row_<GOOD>_amount" }
		blockoverride "row_rate" { text = "st_res_row_<GOOD>_flow" }
		blockoverride "row_rate_tooltip" { tooltip = "st_res_row_<GOOD>_rate_tt" }
		blockoverride "row_last" { text = "st_res_row_<GOOD>_last" }
		blockoverride "row_decay" { text = "st_res_row_<GOOD>_decay" }
		blockoverride "row_decay_tooltip" { tooltip = "st_res_row_<GOOD>_decay_tt" }
		blockoverride "row_price" { text = "st_res_row_<GOOD>_price" }
		blockoverride "row_policy" { text = "st_res_row_<GOOD>_policy" }
		blockoverride "row_policy_reason" { text = "st_res_row_<GOOD>_policy_reason" }
		blockoverride "row_history" {
			te_hist_st_res_<GOOD> = {}
		}
		blockoverride "row_settings_toggle" {
			onclick = "[GetVariableSystem.Toggle('st_res_policy_<GOOD>_open')]"
		}
		blockoverride "row_settings_open" {
			visible = "[GetVariableSystem.Exists('st_res_policy_<GOOD>_open')]"
		}
		blockoverride "row_settings_closed" {
			visible = "[Not(GetVariableSystem.Exists('st_res_policy_<GOOD>_open'))]"
		}
		blockoverride "row_settings_shown" {
			visible = "[Or( GetVariableSystem.Exists('st_res_row_<GOOD>_open'), GetVariableSystem.Exists('st_res_policy_<GOOD>_open') )]"
		}
		blockoverride "row_policy_panel" {
			widget_je_st_res_policy_panel = {
				blockoverride "policy_panel_context" {
					datacontext = "[GetScriptedGui('st_res_policy_<GOOD>_sgui')]"
				}
				blockoverride "policy_value_policy" { text = "st_res_row_<GOOD>_policy" }
				blockoverride "policy_value_buy_thr" {
					text = "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_buy_thr').GetValue|+0]"
				}
				blockoverride "policy_value_sell_thr" {
					text = "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_sell_thr').GetValue|+0]"
				}
				blockoverride "policy_value_max_flow" {
					text = "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_max_flow').GetValue|0]"
				}
				blockoverride "policy_value_floor_pct" {
					text = "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_floor_pct').GetValue|0]"
				}
				blockoverride "policy_value_ceil_pct" {
					text = "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_ceil_pct').GetValue|0]"
				}
				blockoverride "policy_value_budget" {
					text = "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_budget').GetValue|0]"
				}
				blockoverride "policy_value_price_memory" {
					text = "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_price_memory').GetValue|0]"
				}
				blockoverride "policy_value_ramp" {
					text = "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_ramp').GetValue|0]"
				}
			}
		}
	}
```

What each part does:

- `row_toggle` / `row_open` / `row_closed` share one GUI-only key, `st_res_row_<GOOD>_open`: clicking the good's name shows or hides its figures and Policy Settings, and swaps the chevron beside the name. The key is absent until the first click, so a new good's row starts collapsed like the others. `st_res_row_collapse_tooltip` is shared.
- `row_status` is the status icon's hover (`st_res_row_<GOOD>_status`: the word and the reason); `row_status_idle` / `_storing` / `_withdrawing` / `_blocked` each show one icon on one value of `st_res_<GOOD>_disp_status`, so exactly one is drawn.
- `row_fill` drives the fill bar; `row_target_marker` / `row_floor_marker` place the two markers and hide each at its end of the bar (the display values above put it there when the policy does not use that bound).
- `row_auto` shows the lit policy icon over the always-drawn dimmed one; `row_auto_tooltip` is its hover, the good's policy and what it is doing.
- The row has no hover of its own (2026-10-27): `row_stock_tooltip` is the Stock bar's (stored, capacity, the markers), `row_rate_tooltip` and `row_decay_tooltip` the expanded Rate Setting and Decay lines' (the rate the hub actually trades; the decay's sources), and `row_rate_short` the rate between the - and + buttons.
- `row_stored` … `row_policy_reason` are the expanded figures, one loc key each (file 14).
- `row_history` is the good's fill-by-month chart, shown inside the expanded row: `te_hist_st_res_<GOOD>`, a wrapper `scripts/generators/gen_te_history_charts.py` writes into `gui/te_history_charts_generated.gui` from the one fragment every good shares (`scripts/generators/te_history_charts/strategic_reserve.gui.in`). A new good is one entry in that generator's `ST_RES_GOODS` list, after the others in `st_res_triggers.txt` order, then a run of the generator; never write the chart inline. Its bars read `te_hist_v_st_res_<GOOD>`, which `te_history_record_strategic_reserve_samples` records (file 7g), and its bar tooltip is `st_res_hist_tt_<GOOD>` (file 14). The tooltip key may read only `ScriptContainer` (gotcha #24; `test_history_chart_tooltip_context.py`).
- `row_settings_toggle` / `row_settings_open` / `row_settings_closed` share `st_res_policy_<GOOD>_open`, the Policy Settings subsection, collapsed until opened. `row_settings_toggle` is also the policy icon's click, so the icon opens the settings from the table line; `row_settings_shown` shows the subsection under an expanded row, or under a collapsed one while it is open.
- `row_policy_panel` nests the shared `widget_je_st_res_policy_panel` with the good's `st_res_policy_<GOOD>_sgui` as its datacontext, the policy in force on its "Policy:" line (`policy_value_policy`) and its eight value cells. The value cells put their data function inline in `text` rather than behind a loc key, which is why adding a good needs no per-setting localization.

**`.gui` files need a UTF-8 BOM** — `bom_normalizer` adds one on the next reload, but keep it if you rewrite the file wholesale.

---

## File 11: `common/journal_entries/je_strategic_reserve.txt`

**Nothing to add per good.** The journal entry no longer declares per-good progress bars, buttons or status lines — the widget covers all of it.

---

## Localization templates

### te_modifiers_l_english.yml

```
 country_st_res_<GOOD>_capacity_add:0 "<GOOD_DISPLAY> Reserve Capacity"
 country_st_res_<GOOD>_capacity_add_desc:0 "Maximum <GOOD_DISPLAY lower> that can be held in the national strategic reserve."
 country_st_res_<GOOD>_decay_add:0 "<GOOD_DISPLAY> Reserve Decay"
 country_st_res_<GOOD>_decay_add_desc:0 "Fraction of the <GOOD_DISPLAY lower> stockpile lost to <REASON> per year."
```

`<REASON>` → "spoilage" for food, "corrosion and obsolescence" for arms, "airframe fatigue and obsolescence" for aeroplanes, "mechanical degradation and obsolescence" for tanks, etc. Match the existing voice.

### te_journal_entries_l_english.yml

Nothing per good. The entry's reason doesn't list the goods, and the `je_strategic_reserve_desc` that did is gone: nothing rendered it (#1212).

### te_miscellaneous_l_english.yml (widget row cells + flow modifier names)

All row expressions use `JournalEntry.GetCountry…`, **not** `ROOT…` — the widget's data context is the journal entry, not a scripted button.

```
 st_res_<GOOD>_store_flow:0 "Strategic Reserve <GOOD_DISPLAY> Intake"
 st_res_<GOOD>_withdraw_flow:0 "Strategic Reserve <GOOD_DISPLAY> Release"
 st_res_row_<GOOD>_name:0 "@<GOOD>! #bold <GOOD_DISPLAY>#!"
 st_res_row_<GOOD>_status:0 "[JournalEntry.GetCountry.GetCustom('st_res_<GOOD>_mode_text')]\n[JournalEntry.GetCountry.GetCustom('st_res_<GOOD>_reason_text')]"
 st_res_row_<GOOD>_amount:0 "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_stored').GetValue|0] / [JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_capacity')|0] ([JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_fill_pct')|0]%)"
 st_res_row_<GOOD>_flow:0 "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_rate').GetValue|+0]/wk"
 st_res_row_<GOOD>_last:0 "[JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_last_net')|+=1]/wk"
 st_res_row_<GOOD>_decay:0 "[JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_annual_decay_rate')|%1]/yr ([JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_weekly_decay')|1]/wk)"
 st_res_row_<GOOD>_stock_tt:0 "#bold Stored:#! [JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_stored').GetValue|0] / [JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_capacity')|0] ([JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_fill_pct')|0]%)\n$st_res_row_stock_markers_tt$"
 st_res_row_<GOOD>_rate_tt:0 "#bold [concept_st_res_active_rate]:#! #v [JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_actual_rate')|+1]#! a week"
 st_res_row_<GOOD>_decay_tt:0 "#bold Decay:#! [JournalEntry.GetCountry.GetModifier.GetValueWithBreakdownFor('country_st_res_<GOOD>_decay_add')] of the stockpile a year"
 st_res_row_<GOOD>_auto_tooltip:0 "#bold [concept_st_res_policy]:#! $st_res_row_<GOOD>_policy$\n$st_res_row_<GOOD>_policy_reason$\n#italic Click to show or hide its settings.#!"
 st_res_row_<GOOD>_rate_short:0 "[JournalEntry.GetCountry.MakeScope.Var('st_res_<GOOD>_rate').GetValue|+K]"
 st_res_row_<GOOD>_rate_up_tt:0 "[concept_st_res_rate_setting]: #v [THIS.Var('st_res_<GOOD>_rate').GetValue|+0]#! → #v [THIS.ScriptValue('st_res_<GOOD>_rate_after_up')|+0]#! a week"
 st_res_row_<GOOD>_rate_down_tt:0 "[concept_st_res_rate_setting]: #v [THIS.Var('st_res_<GOOD>_rate').GetValue|+0]#! → #v [THIS.ScriptValue('st_res_<GOOD>_rate_after_down')|+0]#! a week"
 st_res_row_<GOOD>_rate_stop_tt:0 "[concept_st_res_rate_setting]: #v [THIS.Var('st_res_<GOOD>_rate').GetValue|+0]#! → #v 0#! a week"
 st_res_ov_held_<GOOD>_full:0 "@<GOOD>! <GOOD_DISPLAY>: full"
 st_res_ov_held_<GOOD>_empty:0 "@<GOOD>! <GOOD_DISPLAY>: empty, with a release set"
```

`amount`, `flow`, `last` and `decay` are **value cells** of the expanded row: the labels beside them (Stored, Rate Setting, Last Week, Decay) are shared keys (`st_res_row_label_*`), so these carry only the figure. `st_res_row_<GOOD>_decay`'s `%N` is per good: enough decimals to show the good's finest decay step, and no more. Grain moves in 5 pp steps (`%0`), oil and Chemicals in 0.05–0.25 pp steps (`%2`), everything else in 0.1–0.7 pp steps (`%1`, as above). Too few decimals and a tech's cut rounds away on the row. The Decay line's hover (`st_res_row_<GOOD>_decay_tt`) carries the exact figure with a hoverable per-source breakdown. The rate buttons' three `_tt` keys are the bases' `custom_tooltip`s (`st_res_increase_rate_base` and its siblings), rendered through the shared button tooltips' `ExecuteTooltip`, so they read `THIS`, the country, not `JournalEntry`.

`@<GOOD>!` is the goods texticon — confirm it exists with `grep -n "icon = <GOOD>$" "$VIC3/game/gui/goods_texticons.gui"` (a mod-only good needs an entry in `gui/zzz_extra_goods_texticons.gui` instead).

### te_miscellaneous_l_english.yml — policy row cells (three more keys)

```
 st_res_row_<GOOD>_price:0 "[JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_price_rel')|%0] (averaged [JournalEntry.GetCountry.MakeScope.ScriptValue('st_res_<GOOD>_price_signal')|+0]%)"
 st_res_row_<GOOD>_policy:0 "[JournalEntry.GetCountry.GetCustom('st_res_<GOOD>_policy_text')]"
 st_res_row_<GOOD>_policy_reason:0 "[JournalEntry.GetCountry.GetCustom('st_res_<GOOD>_policy_reason_text')]"
```

`price` and `policy` are value cells like `amount` (labels Market Price and Reserve Policy); `policy_reason` is the line under the figures.

### te_miscellaneous_l_english.yml — the history chart's bar tooltip (two more keys)

```
 st_res_hist_tt_<GOOD>:0 "$te_hist_tt_date$\n[SelectLocalization( ScriptContainer.HasVariable('te_hist_v_st_res_<GOOD>'), 'st_res_hist_tt_<GOOD>_row', 'te_hist_tt_missing' )]"
 st_res_hist_tt_<GOOD>_row:0 "Filled: #v [ScriptContainer.GetVariableValue('te_hist_v_st_res_<GOOD>')|0]%#!"
```

A bar tooltip renders with only the month's `ScriptContainer` as its context, so these must not read `JournalEntry` (gui_modding_guide.md gotcha #24). The chart's title and legend (`st_res_hist_title`, `st_res_hist_legend`) are shared.

### te_miscellaneous_l_english.yml — the chart viewer's header (one more key)

```yaml
 te_chart_st_res_<GOOD>_title:0 "$je_strategic_reserve$: $<GOOD>$"
```

The header of the good's full-screen chart viewer (`te_chart_st_res_<GOOD>_popup`, which `gen_te_history_charts.py` writes once the good is in `ST_RES_GOODS`; its `POPUP_TITLES` names this key). The chart's own title is the shared "Fill by Month", so the header names the good, spliced from the good's own name. `test_te_history_charts.py`'s `ViewerTest` fails without it.

Everything else the policy panel shows — policy names, preset names, settings labels, all the tooltips and all ten explanations — is shared across goods and already exists.

---

### te_concepts_l_english.yml (flow modifier descs)

```
 st_res_<GOOD>_store_flow_desc:0 "This hub is purchasing <GOOD_DISPLAY lower> for the strategic reserve."
 st_res_<GOOD>_withdraw_flow_desc:0 "This hub is releasing <GOOD_DISPLAY lower> from the strategic reserve."
```

The three control-button tooltips (`st_res_row_decrease_tooltip`, `st_res_row_stop_tooltip`, `st_res_row_increase_tooltip`) are shared across all goods — they already exist.

`organize_loc.py` will re-sort these on the next mod_state_server reload. Don't worry about exact insertion position — alphabetical-ish is enough for diff readability.

---

## Optional: per-tech decay reduction `INJECT:` blocks

In `common/technology/technologies/modified.txt`, add an INJECT for any tech that should reduce the new good's decay. Pattern:

```
INJECT:<tech_id> = {
	modifier = {
		country_st_res_<GOOD>_decay_add = -0.005
	}
}
```

Decay reduction values are small — typically 5-25% of the base decay rate per tech. For grain (base 0.25), `canneries` and friends reduce by 0.05 each. For ammunition (base 0.02), `dynamite` reduces by 0.005. Pick comparably.
