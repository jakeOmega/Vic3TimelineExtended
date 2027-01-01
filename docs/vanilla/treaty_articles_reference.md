# Treaty Articles — Reference & Design

## Overview

This document is the reference for all custom treaty articles in the Vic3TimelineExtended mod. Each article includes historical motivation, mechanical design, implementation details (required inputs, modifiers, effects, AI weights), and engine constraints. Articles 1–4, 6 and 8 and the two "additional" articles (Forced Disarmament, Cultural Exchange) are implemented; Articles 5, 7, 9, 11, 12 and 13 are **unbuilt designs**, each marked at its heading, and Article 10 was dropped. When adding new treaty articles, follow the patterns and constraints documented here. Each enforceable article's AI demand weight (`proposal_weight` and `wargoal_score_multiplier`), or the reason it has none, is listed in `docs/systems/mod_systems/treaties.md` § "AI demand weights".

### Engine Constraints Reference

- **`source_modifier` / `target_modifier`** in treaty articles are **country-scoped** — they apply flat country modifiers for the treaty's duration. There is no built-in mechanism for a treaty article to apply a persistent state-scoped modifier to a specific `input_state`.
- **State-scoped effects** must be done via `on_entry_into_force` → `add_modifier` on the state, with a corresponding `on_break` / `on_withdrawal` → `remove_modifier`. This requires tracking which state the modifier was applied to.
- **`required_inputs`** supports: `state`, `country`, `company`, `goods`, `law_type`, `building_type`, `strategic_region`, `text`. The mod already has generic `company` GUI support. `state` input uses the existing state picker.
- **Vanilla state-targeting articles**: `treaty_port` (cedes state control), `transfer_state` (transfers ownership). Both use `input_state` in `scope:article_options`.
- **`non_fulfillment`** can enforce conditions with `consequences = freeze` (treaty frozen if violated).
- **`source_modifier` / `target_modifier` are automatically applied and removed** by the engine when the treaty is active/broken — no manual cleanup needed. But they only accept country-scope modifiers.
- **For state-scoped effects that persist while the treaty is active**, the cleanest pattern is: `on_entry_into_force` adds a modifier to the state + sets a variable on the state, and `on_break`/`on_withdrawal` removes them. An `on_action` (yearly/monthly) can reapply if needed. **The hooks are not enough on their own:** a treaty that ends because a party is annexed leaves the state's modifier and variable behind, and so does a state that changes hands while the treaty stands (a Free Port outlived its treaty after an annexation, 2026-10-04). The four state-input articles (Minority Protection, Free Port, Religious Mission Rights, Demilitarized Zone) share one apply/clear effect pair each in `common/scripted_effects/treaty_article_effects.txt`, and `te_sync_state_treaty_articles` clears a state no longer conceded under an in-force article, monthly and on `on_state_owner_change`, where `te_restore_state_treaty_articles` also restores a state that returns to its conceder. A new state-input article joins both. See `docs/guides/scripting_best_practices.md` § "A Treaty Article's State-Side Effects Must Be Checked Against the Treaty".
- **Company throughput**: `country_company_throughput_bonus_add` (country scope) boosts all companies. There is no per-company modifier — company benefits are country-wide or via building-level effects.
- **Involvement needs two fields**, `max_target_involvement = N` and `target_involvement_applies_to = source_country | target_country | mutual`, placed after `cost` / `relations_*` as vanilla does. Without them an article builds no Involvement (interest tiers), and nothing reports it. The side names the **local** party; the other gains up to N wherever that party is local, scaled by its locality, within the 5,000 cap on all treaties and pacts. On a directed article it is the side carrying the leverage line, or the side that does not pay maintenance. Use vanilla's figure for the nearest analogue (investment rights and embassies 2,000, guarantees and military assistance 1,000, alliance 3,000 mutual); a one-off transfer or an imposed restriction builds none and carries `# REVIEWED YYYY-MM-DD (involvement): why` on its opening line. Values for the mod's articles: `docs/systems/mod_systems/treaties.md` § Involvement. `treaty_leverage_side_audit` checks it.
- **`country_treaty_leverage_generation_add` goes on the DOMINATED party's block.** The engine generates that leverage *against* the country whose `source_modifier` / `target_modifier` carries it — it is not "leverage this country generates". Vanilla: `guarantee_independence` puts it on the *guaranteed* party (`target_modifier`, while `possible` requires the source to outrank the target); `foreign_investment_rights`, `trade_privilege` and `host_power_bloc_embassy` put it on the party that *grants* the concession (`source_modifier`). It only pays out while the dominant party leads a power bloc, and it is generated per pair. Getting this backwards is silent — no log line, no validation error, just influence flowing the wrong way; it shipped inverted on all five monetary articles (110–114) and was corrected 2026-09-21.
- **A term for the treaty's length goes in `ai = { contextual_accept_score }`**, the one AI field with `scope:treaty` (1.15); `inherent_accept_score` has none. Every ongoing article takes the vanilla term that fits who commits: vanilla's `treaty_binding_period_commitment_acceptance` when the source commits (a guarantee, aid, an imposed restriction), its mirror when the target does, the alliance term for a mutual article (except Grid Interconnection, where both sides gain for a longer term, since ending it can disrupt power prices), and the money transfer's factor for a quantity given for the treaty's length. One-off articles and concessions take none. The table and the values: `docs/systems/mod_systems/treaties.md` § "Treaty Length and the AI"; `test_treaty_length_ai.py` fails on an article with no declared pattern.

---

## Article 1: Minority Protection Treaty

### Historical Context
Russia's claims to protect Orthodox Christians in the Ottoman Empire; Austria's protection of Catholics in the Balkans; League of Nations minority treaties after WWI; modern UN minority rights frameworks. A Great Power forces a weaker nation to guarantee rights of a cultural or religious minority, reducing assimilation pressure on that group.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | `state` |
| **Cost** | 100 |
| **Flags** | `can_be_enforced`, `can_be_renegotiated`, `hostile` |
| **Usage Limit** | `once_per_side_with_same_inputs` |
| **Maintenance** | `target_country` |
| **Unlock Tech** | `international_relations` |

### Effects

**On the target state** (applied via `on_entry_into_force` on `input_state`, removed on `on_break`/`on_withdrawal`):
- `state_assimilation_mult = -0.5` — Halves assimilation rate in that state (minorities keep their culture)
- `state_conversion_mult = -0.5` — Halves religious conversion rate
- `state_migration_pull_mult = 0.1` — Slight migration pull (minorities feel safer coming there)

**On the source country** (the conceding side, via `source_modifier`):
- `country_legitimacy_base_add = -10` — Legitimacy hit: the government looks weak for ceding sovereignty over internal affairs
- `country_authority_cost_add = 200` — Authority cost: enforcing foreign-imposed protections is costly

**On the target country** (the protector, via `target_modifier`):
- `country_prestige_mult = 0.05` — Modest prestige for championing minority rights

### Non-Fulfillment
No non-fulfillment conditions - the treaty is enforced via the state modifier.

### Can Ratify
Besides the duplicate check (`no_duplicate_treaty_article`), the protector — the **target**, which pays the upkeep, gains the prestige and whose culture and religion the AI block weighs — must belong to a power bloc with the `identity_cultural` or `identity_religious` identity (since 2026-10-05). Religious counts too because the AI asks on behalf of a faith as well as a people. The gate is not in `requirement_to_maintain`, so protection already in force stays when the protector leaves its bloc, but a renegotiated treaty must pass it (owner ruling 2026-10-05). Since 2026-11-08 `possible` tests it too, on `scope:other_country`, because a war goal enforcing the article checks `possible` and not `can_ratify`.

### AI Design
- `article_ai_usage = { request }` — AI demands this from others
- AI Great Powers with `protective` or `domineering` attitude request this from countries that discriminate against shared heritage cultures
- Source reluctance scales with: primary culture pop fraction in the target state (higher = more reluctance), number of discriminated cultures (more = more reluctance), country rank difference
- Target benefit: prestige, relations with minorities

### Implementation Notes
- Define static modifier `minority_protection_state_modifier` in `extra_modifiers.txt` with the state-scoped effects
- In `on_entry_into_force`: apply modifier to `input_state`, set variable `has_minority_protection` on the state
- In `on_break`/`on_withdrawal`: remove modifier and variable from the state
- The state variable can be used by events (e.g., "Minority group appeals to protecting power after pogrom")
- **Localization**: Need loc keys for the modifier, its desc, the article name, desc, effects_desc, article_short_desc

### Event Hooks
Consider companion events:
- **Minority Appeal** — If a country with this treaty enacts a discriminatory law, the protecting power gets an event to respond (diplomatic incident, generate war goal, etc.)
- **Cultural Festival** — Periodic positive event in the protected state about minority cultural flourishing

---

## Article 2: Free Port Concession

### Historical Context
The Canton System restricted foreign trade to a single port (Guangzhou). The Treaty of Nanking opened Shanghai, Ningbo, Fuzhou, Amoy, and Canton as "treaty ports." Hamburg, Singapore, Hong Kong, and Danzig operated as free ports. The Open Door Policy demanded equal trade access in China. Free port status eliminates tariffs in a specific location, boosting trade at the cost of sovereignty.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | `state` |
| **Cost** | 75 |
| **Flags** | `can_be_enforced`, `can_be_renegotiated`, `hostile`, `giftable` |
| **Usage Limit** | `once_per_side_with_same_inputs` |
| **Maintenance** | `target_country` |
| **Unlock Tech** | `international_trade` |
| **Relations** | `relations_progress_per_day = -0.25`, `relations_improvement_min = 0` |

### Effects

**On the target state** (via `on_entry_into_force` modifier on `input_state`):
- `state_tariff_import_add = -1.0` — Eliminates import tariffs in that state (the `-1.0` should override any tariff rate, effectively zeroing it; needs testing for edge cases with compounding modifiers)
- `state_tariff_export_add = -1.0` — Eliminates export tariffs
- `state_trade_capacity_add = 10` — Massive boost to trade capacity (more trade routes can pass through)
- `state_trade_quantity_mult = 0.5` — 50% more goods flow through trade routes here
- `state_migration_pull_add = 10` — Attracts merchants and settlers
- `state_assimilation_mult = -0.25` — Cosmopolitan trading hub preserves cultural diversity

**On the source country** (conceding tariff sovereignty):
- `country_authority_cost_add  = 100` — Authority cost for ceding fiscal control over a state
- No prestige/legitimacy penalty if `giftable` — sometimes countries voluntarily open ports

**On the target country** (the one whose traders benefit):
- `country_prestige_mult = 0.03` — Minor prestige for forcing open a port

### Visibility / Possible
- Target state must be coastal (`is_coastal = yes`)
- Source country must not have `law_isolationism` (exception: `law_canton_system` — historically this is how the Canton system gets broken)
- Should NOT be usable if the state already has a treaty port (`is_treaty_port = no`) — free port is a distinct concept, but stacking with treaty port would be weird

### State Valid Trigger
```
state_valid_trigger = {
    scope:input = {
        is_coastal = yes
        owner = root  # Must be source country's state
    }
}
```

### Non-Fulfillment
The source country must maintain trade laws permitting trade (not `law_isolationism`):
```
non_fulfillment = {
    consequences = freeze
    conditions = {
        monthly = {
            scope:article = {
                source_country = {
                    NOT = { has_law = law_type:law_isolationism }
                }
            }
        }
    }
}
```

### AI Design
- `article_ai_usage = { request offer }` — AI can demand it from weaker nations OR offer it as a concession
- Evaluation: Commercial-minded AI (high trade, `laissez_faire`) more likely to request. Source reluctance based on state GDP (rich ports hurt more to give away tariff-free)
- Nations with `law_free_trade` already have no tariffs — AI should deprioritize requesting this from free-trade nations

### Implementation Notes
- Define `free_port_state_modifier` in `extra_modifiers.txt`
- Apply/remove via `on_entry_into_force` / `on_break` / `on_withdrawal` on `input_state`
- Consider: should this affect the vanilla tariff system mechanically, or just use modifier approximations? The `state_tariff_import_add = -1.0` approach may not perfectly zero out tariffs if other modifiers stack. Test in-game.

---

## Article 3: Corporate Concessions

### Historical Context
European companies in colonial Africa and Asia operated under favorable terms — the British East India Company, Belgian concessions in the Congo, United Fruit Company in Central America, modern Special Economic Zones, Export Processing Zones where labor and environmental laws are relaxed. Multinational corporations lobby for regulatory exemptions as a condition of investment.

### What It Is
Rights for one named company (Private Actors second pass, 2026-11-29; the owner: "for company-specific investment rights"; spec `docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md` § 6.5, "Corporate Concessions, revived"). The source, the granting country, licenses one company of the target, the receiving country, to hold Private Actors concessions in its states. Vanilla's `foreign_investment_rights` opens the source to all of the target's investors; this article opens it to one firm, and to that firm's concessions only, so the engine's investors can build or buy nothing under it. Until then the article was defined with country-wide modifiers and never shown.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | `company`: a firm of the target with a Private Actors record |
| **Cost** | 10 (a first guess), paid by the target (`maintenance_paid_by = target_country`): under investment rights' 25, so three firms' licenses cost more than the general right |
| **Flags** | `can_be_enforced`, `can_be_renegotiated`, `hostile` |
| **Usage Limit** | `once_per_side_with_same_inputs`: one article a firm |
| **Involvement** | 1,000, the source local |
| **Unlock Tech** | `corporate_charters` |
| **Visible** | `te_pa_on = yes`, the Private Actors rule |

### Effects
No `source_modifier` or `target_modifier`: the article does nothing itself. The country-wide company throughput, radicals, authority cost, prestige and company construction efficiency it carried before went with the revival (spec § 11 call 7), since the privilege is the concession's own. The named firm's concessions read the article as their legal basis 4, `te_pa_cn_b_cc` in `common/scripted_triggers/te_pa_abroad_triggers.txt`: an article in force, source the host, target the home, `input_company ?= scope:te_pa_cn_firm`, so two firms of one home in one state read it apart. Under basis 4 a concession:
- may open, the firm's search trying the host's states, and stands when the host later closes (plan P4: closure takes the open world and new openings only);
- is paid a subsidy at a license's multiple, `te_pa_cn_priv_mult_base` (0.75) times its upkeep at its strength, which the host pays on its budget as Concession Subsidies;
- gains `te_pa_ceiling_cn_legal_cc` (10) on its ceiling, against 20 for investment rights, a subject or a power bloc.

The basis code (`te_pa_cn_basis_code`) takes the first basis that holds, in the order subject, investment rights, bloc, this article, the open world, so where the home holds a stronger basis in the host the article adds nothing. A firm's pledge of rights (the petition for investment rights) is kept by any basis, this article included.

### Company Valid Trigger
```
company_valid_trigger = {
    exists = scope:other_country
    scope:input = {
        owner = scope:other_country
        has_variable = te_pa_init
    }
}
```
ROOT is the source, `scope:other_country` the target. The mod's generic company picker lists only the source's companies (`article_input_company_list_source_only`, right for Seize and Disband Company), so this article has two lists of its own in `gui/right_click_menu.gui`, as vanilla's monopoly article does: `WarGoalDraft.GetHolder.GetCompanies` in a war goal, and `ArticleDraft.GetValidCompanies` unfiltered in the treaty designer.

### Possible / Can Ratify
- `possible` (ROOT the source): diplomatic relevance; neither party decentralized; the target keeps private ownership (not Command Economy or Cooperative Ownership) and has a firm with a record (`any_company = { has_variable = te_pa_init }`), as the monopoly article's target must own a company.
- `can_ratify`: the duplicate check, and the source not closed to the target, `te_pa_cn_host_closed = { HOME = scope:target_country }` (Isolationism, the Canton System, Sakoku, Command Economy or Cooperative Ownership, or an embargo either way), in a custom tooltip (`te_pa_cc_host_open_tt`). A host that closes later does not end an article in force.

### Non-Fulfillment
The article freezes once the source ends private ownership (`law_command_economy` or `law_cooperative_ownership`: collectivized economies don't grant corporate concessions). A `non_fulfillment` condition is the breach, true when the source is in breach, and with no `max_consecutive_contraventions` (vanilla's default, 0) the first true month freezes it. Until 2026-11-29 the condition was a `NOR` of the two laws, the other way round, which froze every article at once:
```
non_fulfillment = {
    consequences = freeze
    conditions = {
        monthly = {
            scope:article = {
                source_country = { te_pa_private_ownership_ended = yes }
            }
        }
    }
}
```

### Requirement to Maintain
An article in force breaks once the company it names is gone or no longer the target's (sold or seized abroad, its home annexed), so the target stops paying for a license nobody holds. Vanilla's form for an input that goes (`14_treaty_port.txt`: `exists = scope:article.input_state`), read only in force, since `company_valid_trigger` already holds a draft to the target's firms:
```
requirement_to_maintain = {
    trigger = {
        custom_tooltip = {
            text = te_pa_cc_firm_stands_tt
            trigger_if = {
                limit = { exists = scope:is_treaty_active }
                scope:article.input_company ?= { owner = scope:article.target_country }
            }
            trigger_else = { always = yes }
        }
    }
}
```
Not tied to the rule: off pauses, on resumes.

### The Rule Off
The article leaves the designer. One in force stays: nothing reads it while the rule is off, and the firm's concessions read it again when the rule comes back on (off pauses, on resumes). Its target pays its upkeep meanwhile, and either side may withdraw.

### AI Design
A wide gate weighted for the AI, no locks (the owner's rule for diplomacy). Every figure is a first guess.
- `article_ai_usage = { request }`; `evaluation_chance` (ROOT only) 0.05, +0.1 for a great power, +0.05 under Laissez-Faire or Interventionism.
- `company_input_filter` (ROOT the source, `scope:other_country` the target, `scope:input` the candidate): the AI names only a firm that seeks or holds a concession in the source (`te_pa_cc_firm_wants_in`: its last search's ask, `te_pa_cn_ask_host`, is the source, or a slot of the source's states holds it), and only where its country cannot already invest there (`te_pa_cc_home_invests`: bases 1–3). Both triggers are in `common/scripted_triggers/te_pa_rights_triggers.txt` and read the temporary scopes `te_pa_home`, `te_pa_cn_bhost` and `te_pa_cn_firm`, as the concession's own basis triggers do.
- The source's acceptance: −60, −20 with Trade Unions in government, +15 with Industrialists, −30 when domineering or belligerent toward the target.
- The target's: +15; −20 outside Laissez-Faire and Interventionism (`AI_NOT_CAPITALIST_ECONOMY`, a tilt in place of the old lock: private ownership, the legal gate, is in `possible`); +15 when domineering toward the source, +10 with Industrialists in government, +10 under Laissez-Faire, −20 when genial or cooperative toward it. Then −100 where its country can already invest in the source (`AI_CC_INVESTS_ALREADY`); otherwise, once the company is set, +20 when the firm seeks or holds a concession there (`AI_CC_FIRM_WANTS_IN`) and −50 when it does neither (`AI_CC_FIRM_STAYS_OUT`).
- `combined_acceptance_cap_max = 50`, vanilla's cap on its monopoly article: one article on the usual terms (15, +20 the firm wants in, +10 Laissez-Faire: 45) scores as before, and stacking licenses for several firms adds at most 5 more. A first guess.
- No `proposal_weight` or `wargoal_score_multiplier` (a `# REVIEWED … (ai_demand_weight)` tag says why): the filter and the score carry the worth test. A war goal pressing it is not weighted.

An AI government that takes up a firm's petition for rights signs investment rights, not this article (`te_pa_rights_ai_treaty`).

### Unverified in Game
That the designer lists the target's firms (spec § 7 fact 3), and that `input_company` compares with a company scope in an article scope. The self-check `cc_names_firm` reads both from the first article in force (`te_pa_cc_check`, `common/scripted_effects/te_pa_rights_effects.txt`), and play-test 262 looks in the window. Fallback: a scripted button on the host's Abroad section granting a named foreign firm the right, held in script and read as basis 4.

### Event Hooks (ideas, unbuilt)
- **Labor Unrest** — Workers in the concession country strike against foreign corporate privileges
- **Environmental Scandal** — Foreign company's negligence causes pollution/disaster, source country must decide whether to crack down

---

## Article 4: Enforce Privatization

### Historical Context
IMF structural adjustment programs requiring privatization of state enterprises; post-Soviet privatization; colonial powers forcing open markets; Washington Consensus conditionality. A stronger nation forces the weaker to privatize state-owned buildings.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | None (country-wide effect) |
| **Cost** | 150 |
| **Flags** | `can_be_enforced`, `hostile` |
| **Usage Limit** | `once_per_side` |
| **Maintenance** | `target_country` |
| **Unlock Tech** | `stock_exchange` or `central_banking` |

### Effects

The engine has a built-in `country_force_privatization_bool` modifier (used by `law_laissez_faire`). This is the most direct approach.

**Source modifier** (country being forced to privatize):
- `country_force_privatization_bool = yes` — Forces all government-owned buildings to be privatized (vanilla mechanic)
- `country_authority_cost_add = 200` — Massive authority cost from losing control of state enterprises

**Target modifier** (the country demanding privatization):
- `country_prestige_mult = 0.05` — Prestige from imposing economic ideology

### Possible / Can Ratify
```
possible = {
    # Only makes sense if the source has state-owned buildings
    scope:other_country = {
        NOT = {
            has_law = law_type:law_laissez_faire  # Already privatized
        }
    }
}

can_ratify = {
    scope:source_country = {
        NOR = {
            has_law = law_type:law_laissez_faire  # Already forced
            has_law = law_type:law_command_economy  # Would require law change first
        }
    }
}
```

### Non-Fulfillment
Should always be fulfilled unless they change to command economy, I think.

### AI Design
- `article_ai_usage = { request }` — AI demands from weaker nations
- Nations with `law_laissez_faire` or `law_interventionism` + `ig_industrialists` in power are most likely to demand this
- Source reluctance: extremely high for `law_command_economy` countries, moderate for `law_interventionism`, low for countries already trending toward privatization

### Implementation Notes
- This is relatively simple since `country_force_privatization_bool` already exists as a modifier
- Consider pairing with `law_commitment` to `law_laissez_faire` for a more comprehensive "structural adjustment" package — but that's a diplomatic play design question, not an article implementation question
- The `country_disable_non_company_privatization_bool` modifier could also be relevant (prevents privatization EXCEPT to companies)

---

## Article 5: Arms Licensing Agreement

> **Unbuilt design.** No arms-licensing article exists (checked against `common/treaty_articles/` on 2026-09-26). The section below is the proposal as written, kept for reference; nothing in it is in the game.

### Historical Context
Lend-Lease programs; Soviet arms exports to client states; French Mirage jet sales; modern US Foreign Military Sales (FMS) program; licensed production of foreign weapons (e.g., Japan producing F-15s under license). One country grants another access to its military technology in exchange for economic benefits to its arms industry.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | `company` (arms company in the source/provider country) |
| **Cost** | 200 |
| **Flags** | `can_be_renegotiated`, `friendly` |
| **Usage Limit** | `once_per_side` |
| **Maintenance** | `target_country` |
| **Unlock Tech** | `military_statistics` (era 3+) |
| **Relations** | `relations_progress_per_day = 0.5`, `relations_improvement_max = 30` |

### Direction Convention
- **Source country** = the arms provider (their company benefits from exports)
- **Target country** = the one receiving arms technology

The company input selects one of the source country's companies (the arms manufacturer). Since this is a benefit to the source, they "offer" it — so `article_ai_usage = { offer }`.

### Effects

**Source modifier** (arms provider):
- `country_military_goods_cost_mult = 0.05` — Slight domestic military cost increase (production capacity diverted to exports)
- Consider adding a throughput bonus for the specific arms company's building types (the building-specific design once proposed for Corporate Concessions), but this may be unnecessary — the main benefit to the source is diplomatic influence and the arms company is a flavor input rather than a mechanical target

**Target modifier** (arms recipient):
- `country_military_tech_spread_mult = 0.15` — Faster military tech adoption from using foreign weapons
- `unit_experience_gain_mult = 0.1` — Training benefits from modern equipment
- `country_military_goods_cost_mult = -0.1` — Cheaper military goods (foreign supplier subsidizes)

**Stacking guard:** The `once_per_side` usage limit means each pair of countries can only have one arms deal. However, a target could have arms deals with multiple different source countries. To prevent abuse (e.g., stacking 5 deals for -50% military goods cost), consider adding a `can_ratify` check that limits the target to at most one active arms licensing article, similar to the `science_aid` duplicate check.

### Company Valid Trigger
The selected company should be in the arms industry. Use an explicit list of arms-related company types:
```
company_valid_trigger = {
    OR = {
        # Country-specific arms companies
        is_company_type = company_type:company_krupp
        is_company_type = company_type:company_rheinmetall
        is_company_type = company_type:company_armstrong_whitworth
        is_company_type = company_type:company_schneider_creusot
        is_company_type = company_type:company_skoda
        is_company_type = company_type:company_manfred_weiss
        is_company_type = company_type:company_hanyang_arsenal
        is_company_type = company_type:company_foochow_arsenal
        is_company_type = company_type:company_imperial_arsenal
        is_company_type = company_type:company_izhevsk_arms_plant
        is_company_type = company_type:company_putilov_company
        is_company_type = company_type:company_famae
        is_company_type = company_type:company_colt_firearms
        is_company_type = company_type:company_william_cramp
        is_company_type = company_type:company_ansaldo
        is_company_type = company_type:company_john_brown
        is_company_type = company_type:company_trubia
        is_company_type = company_type:company_zastava
        is_company_type = company_type:company_fcm
        is_company_type = company_type:company_saint_etienne
        is_company_type = company_type:company_mitsubishi
        is_company_type = company_type:company_fundicao_ipanema
        is_company_type = company_type:company_rossi
        is_company_type = company_type:company_secn
        is_company_type = company_type:company_hispano_suiza
        is_company_type = company_type:company_stabilimento_tecnico_di_fiume
        is_company_type = company_type:company_wadia_shipbuilders
        # Generic arms/munitions companies
        is_company_type = company_type:company_basic_munitions
        is_company_type = company_type:company_basic_shipyards
    }
}
```
**Note:** This list should be verified at implementation time against all company types that have `building_arms_industry`, `building_artillery_foundry`, `building_munition_plant`, or `building_military_shipyard` in their `building_types` block.

### Possible
The source country (arms provider) should be militarily more advanced than the target:
```
possible = {
    # Source must have arms companies
    scope:other_country = {
        any_company = { owner = prev }
    }
    NOT = { has_war_with = scope:other_country }
    # Source should be more militarily advanced (science_aid pattern)
    root.techs_researched > scope:other_country.techs_researched
}
```
Alternatively, could check specifically for military tech count rather than total techs. The `science_aid` article uses `root.techs_researched > scope:other_country.techs_researched` plus `root.country_rank > scope:other_country.country_rank` as the pattern.

### AI Design
- `article_ai_usage = { offer }` — Source country offers arms deals to build influence
- Evaluation: Military-focused AI more likely to request. Nations at war or with rivals evaluate higher.
- Source wants: allies, influence, money. Target wants: military edge.
- Should deprioritize if countries are rivals or have poor relations

### Event Hooks
- **Technology Transfer Scandal** — Arms secrets leak to a third country
- **Arms Embargo Violation** — If the target goes to war with a country friendly to the source, the source faces pressure to cancel the deal

---

## Article 6: Religious Mission Rights

### Historical Context
Missionary activity in colonial territories; the "Christianization" of Africa, Asia, and the Americas; Jesuit missions in Japan and China; Ottoman Capitulations granting religious privileges to foreign powers; the French protectorate over Catholics in the Levant. A foreign power secures the right to send missionaries to convert populations.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | `state` |
| **Cost** | 50 |
| **Flags** | `can_be_enforced`, `can_be_renegotiated`, `hostile` |
| **Usage Limit** | `once_per_side_with_same_inputs` |
| **Maintenance** | `target_country` |
| **Unlock Tech** | `colonization` or `pan_national_agitation` |
| **Relations** | `relations_progress_per_day = -0.25` |

### Effects

**On the target state** (via `on_entry_into_force` modifier):
- `state_conversion_mult = 1.0` — Doubles conversion rate (missionaries actively proselytizing)

The conversion direction in V3 is toward the state religion of the owning country. This article is interesting because the *target* power wants the population converted to THEIR religion, but the conversion mechanic pushes toward the source country's state religion. 

**Design Challenge**: V3's conversion mechanic converts pops to the country owner's religion — not to a specific foreign religion. We can't directly make pops convert to the *target country's* religion via the `state_conversion_mult` modifier.

**Workaround approaches:**

**Option A: Boost conversion rate in source country's state (simple but wrong direction)**
The modifier boosts conversion speed. Since conversion pushes toward the source country's state religion, meaning the source country's own pops convert faster. This doesn't match the fantasy of missionaries going abroad.

**Option B: Periodic `convert_population` effect (recommended)**
Use an `on_yearly_pulse_state` on_action to check for states with a `religious_mission_rights` variable, then use the `convert_population` effect to shift pops toward the target country's religion. This is the same effect used by vanilla decisions (Oman ibadi conversion, Japan Shinto conversion, power bloc force state religion).

Syntax: `convert_population = { target = <religion_scope> value = <fraction> }` (state-scoped)

The on_action would:
1. Check if the state has a `religious_mission_rights` variable
2. Scope to the variable's stored target country to get their religion
3. Call `convert_population = { target = scope:mission_country.religion value = 0.05 }` (5% of pops per year)

**Option C: Reduce conversion + boost migration (simpler alternative)**
Rather than actively converting, the article:
- Reduces conversion resistance by majority religion: `state_conversion_mult = -0.5`
- Adds `state_migration_pull_add = 5` to attract co-religionists from the target country

### Recommended Design (Option B + state modifier)

**On entry into force:**
- Set `religious_mission_rights` variable on the state, storing the target country as scope
- Apply a state modifier with `state_conversion_mult = -0.25` (slow down counter-conversion)
- Apply a state modifier with `state_migration_pull_add = 5` (draw co-religionists)

**Periodic effect** (via `on_yearly_pulse_state`):
- Check for `has_variable = religious_mission_rights`
- `convert_population = { target = scope:mission_country.religion value = 0.05 }` — 5% of pops shift toward the missionary power's religion each year

**On break/withdrawal:**
- Remove the state variable and modifier

**Source modifier** (government granting mission rights):
- `country_authority_cost_add  = 100` — Political cost of allowing foreign religious influence
- `country_legitimacy_base_add = -5` — Looks weak to domestic devout population
- Consider adding `ig_approval_negative_modifier` on `ig_devout` via `on_entry_into_force` for IG reaction

**Target modifier** (the missionary power):
- `country_prestige_mult = 0.03` — Prestige from spreading the faith

### Non-Fulfillment
Source country must not have `law_state_atheism` (which bans religion entirely):
```
non_fulfillment = {
    consequences = freeze
    conditions = {
        monthly = {
            scope:article = {
                source_country = {
                    NOT = { has_law = law_type:law_state_atheism }
                }
            }
        }
    }
}
```

### Can Ratify
Besides the duplicate check (`no_duplicate_treaty_article`), the missionary power — the **target**, which `on_entry_into_force` stores on the state and toward whose religion `religious_mission_conversion_on_action` converts — must belong to a power bloc with the `identity_religious` identity (since 2026-10-05). The gate is not in `requirement_to_maintain`, so missions already in force stay, but a renegotiated treaty must pass it (owner ruling 2026-10-05). Since 2026-11-08 `possible` tests it too, on `scope:other_country`, because a war goal enforcing the article checks `possible` and not `can_ratify`.

### AI Design
- `article_ai_usage = { request }` — Religious powers demand mission rights
- Priority scales with: devout IG political strength, `law_state_religion` active, cultural/religious mismatch with target state
- Source reluctance: high if devout IG is in government and state religion differs

### Event Hooks
- **Religious Tension** — Local clergy clash with foreign missionaries
- **Mass Conversion** — A community converts, causing social upheaval
- **Missionary Expelled** — Source country throws out missionaries, triggering diplomatic incident

---

## Article 7: Extradition Treaty / Extraterritoriality

> **Unbuilt design.** Neither an extradition nor an extraterritoriality article exists (checked against `common/treaty_articles/` on 2026-09-26). Both 7A and 7B below are proposals, kept for reference; nothing in them is in the game.

### Historical Context
Extraterritoriality in China and Japan (foreign citizens judged by foreign courts); Ottoman Capitulations; modern extradition treaties; diplomatic immunity; Status of Forces Agreements (SOFA). Two distinct but related concepts that could be separate articles:

### Article 7A: Extradition Treaty

**Design:** `mutual` article. Both sides agree to return fugitives. Reduces crime (turmoil), boosts law enforcement effectiveness.

| Property | Value |
|---|---|
| **Kind** | `mutual` |
| **Required Inputs** | None |
| **Cost** | 50 |
| **Flags** | `can_be_renegotiated`, `friendly` |
| **Usage Limit** | `once_per_side` |
| **Unlock Tech** | `international_relations` |
| **Relations** | `relations_progress_per_day = 0.25`, `relations_improvement_max = 20` |

**First modifier** (both sides receive):
- `country_authority_add = 25` — Better enforcement from cooperation
- `state_turmoil_effects_mult = -0.05` — Slightly less turmoil (fugitives can't flee across borders)
- `country_bureaucracy_mult = -0.05` — Administrative overhead of processing extradition requests

**Possible / flavor tie-in:** Could require both countries to have `institution_police` at level 1+ (or a dedicated police law like `law_dedicated_police` or `law_militarized_police`). This gates the article behind having a functioning law enforcement system and adds flavor — you can't extradite criminals if neither side has a police force to catch them.

**Second modifier:**
- Same as first (mutual)

### Article 7B: Extraterritoriality Rights

**Design:** `directed` article. Foreign citizens in the source country are subject to the target country's laws, not local laws. Humiliating but historically common for weaker nations.

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | None (country-wide) or `state` (per-state) |
| **Cost** | 100 |
| **Flags** | `can_be_enforced`, `hostile` |
| **Usage Limit** | `once_per_side` |
| **Maintenance** | `target_country` |
| **Unlock Tech** | `international_trade` |
| **Relations** | `relations_progress_per_day = -0.5` |

**Source modifier** (humiliated nation granting extraterritoriality):
- `country_prestige_mult = -0.1` — National humiliation
- `country_legitimacy_base_add = -15` — Government looks weak
- `country_authority_cost_add  = 200` — Can't enforce own laws on foreigners
- `country_treaty_leverage_generation_add = 200` — Leverage from controlling legal jurisdiction. **On the source's block on purpose**: the engine generates this leverage *against* the country carrying the modifier, so it belongs to the humiliated party, not the imperial one. See the placement rule at the top of this file.

**Target modifier** (nation whose citizens enjoy extraterritoriality):
- `country_prestige_mult = 0.05` — Imperial prestige

### AI Design (7B)
- `article_ai_usage = { request }` — Only demanded by significantly stronger nations
- Rank difference matters enormously — this is a tool of imperialist humiliation
- Source extremely reluctant; multiplied by prestige concern

---

## Article 8: Demilitarized Zone

### Historical Context
The Rhineland DMZ after WWI; the Korean DMZ; the Sinai Peninsula after Camp David; the Åland Islands; naval limitations in the Black Sea (Treaty of Paris 1856). A treaty forbids military buildings in a specific state. Violation during war gives the other side a bonus.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | `state` |
| **Cost** | 75 |
| **Flags** | `can_be_enforced`, `can_be_renegotiated`, `hostile` |
| **Usage Limit** | `once_per_side_with_same_inputs` |
| **Maintenance** | `target_country` |
| **Unlock Tech** | `international_relations` |
| **Relations** | `relations_progress_per_day = -0.25` |

### Effects

**On the target state** (via `on_entry_into_force` modifier):
- `state_conscription_rate_mult = -1.0` — No conscription in the DMZ (effectively disables military recruitment)
- `state_building_barrack_max_level_add = -1000` — Prevents construction of barracks (effectively caps at 0)
- `state_building_naval_base_max_level_add = -1000` — Prevents construction of naval bases

**Source modifier** (country forced to demilitarize):
- `country_authority_cost_add = 25` — Sovereignty cost
- `country_prestige_add = -5` — National humiliation

**Note:** Existing barracks/naval bases in the state at the time of the treaty would need to be handled. The max level cap should prevent expansion and cause existing buildings to become over-capacity (the engine should auto-downsize them over time). If not, an `on_entry_into_force` effect could forcibly remove levels. The `non_fulfillment` block below provides a secondary enforcement mechanism.

### Non-Fulfillment (Secondary Enforcement)
```
non_fulfillment = {
    consequences = freeze
    max_consecutive_contraventions = 3
    conditions = {
        monthly = {
            scope:article = {
                input_state = {
                    OR = {
                        any_scope_building = {
                            is_building_type = building_barracks
                            level >= 1
                        }
                        any_scope_building = {
                            is_building_type = building_naval_base
                            level >= 1
                        }
                    }
                }
            }
        }
    }
}
```
**Note**: Need to verify if `scope:article.input_state` works in `non_fulfillment` conditions. If not, use variable tracking.

### DMZ Violation Event
When a war breaks out between the two parties, the target country (the one that imposed the DMZ) gets a temporary combat advantage specifically in the demilitarized state. This represents the strategic value of the DMZ — the enemy cannot pre-fortify or pre-position troops there, giving the enforcing power an initial window of advantage.

**Event trigger** (wired to `on_war_started` or `on_diplomatic_play_started`): Check if the source country has a demilitarized state.

**Effect:** The target country receives a short-term combat modifier applied to the DMZ state:
- `battle_offense_owned_province_mult = 0.15` and `battle_defense_owned_province_mult = 0.15` for `short_modifier_time`
- Applied to the target country's forces fighting in the DMZ state
- Represents the strategic advantage of the enemy having to rush troops into an unfortified position

### State Valid Trigger
```
state_valid_trigger = {
    scope:input = {
        owner = root
        is_capital = no
        # Ideally: should border the target country or be coastal
        OR = {
            scope:other_country = { is_adjacent_to_state = prev }
            is_coastal = yes
        }
    }
}
```

### AI Design
- `article_ai_usage = { request }` — Demanded after wars or in diplomatic plays
- Evaluation: AI demands this for border states, especially after a defensive war
- Source reluctance: scales with military strength, strategic importance of the state

---

## Article 9: Climate Accords

> **Unbuilt design.** The mutual Climate Accords article below was never implemented (checked against `common/treaty_articles/` on 2026-09-26). The climate treaty that shipped is a different article, `enforce_emissions_reduction` (`common/treaty_articles/109_enforce_emissions_reduction.txt`): a directed article that holds a market leader to its major mitigation policies (see `docs/systems/mod_systems/treaties.md` § Emissions Reduction Treaty).

> **Design uncertainty:** This article may not be mechanically interesting enough to justify implementation. The existing Global Warming journal entry system already handles climate policy via scripted buttons. A treaty article would need to add something meaningfully different from what the JE provides. Consider whether this should be kept or folded into the JE system.

### Historical Context
Kyoto Protocol, Paris Agreement, Montreal Protocol. Nations commit to reducing greenhouse gas emissions. Integrates with the mod's existing Global Warming system.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `mutual` |
| **Required Inputs** | None |
| **Cost** | 100 |
| **Flags** | `can_be_renegotiated`, `friendly` |
| **Usage Limit** | `once_per_side` |
| **Unlock Tech** | `environmentalism` (or a late-game tech) |
| **Relations** | `relations_progress_per_day = 0.25`, `relations_improvement_max = 20` |

### Effects

**First modifier** (both countries):
- `country_greenhouse_gas_emissions_mult = -0.1` — 10% reduction in greenhouse gas emissions (integrates with existing Global Warming system)
- `state_pollution_generation_mult = -0.05` — 5% reduction in pollution generation (already wired up to on_actions)

**Second modifier**: Same as first.

**On entry into force**: Both countries get a variable `climate_accord_partner` pointing to the other. This integrates with the existing Global Warming journal entry system — countries with active climate accords could get bonus progress toward emissions targets or unlock additional scripted buttons.

### Integration with Global Warming System
The Global Warming JE already uses scripted buttons (`gw_*`) for climate policies. The climate accord could:
- Unlock a new scripted button pair: "Fulfill Climate Accord" / "Withdraw from Climate Accord"
- Grant a modifier reducing `greenhouse_gas_emissions` by a percentage while active
- Could check `temperature_anomaly_display` and apply escalating pressure to maintain the accord

### Non-Fulfillment
Could track if either country's emissions are increasing (via script value comparison over time). Complex to implement — may be better as an event chain than a `non_fulfillment` block.

### AI Design
- `article_ai_usage = { offer request }` — Both sides can propose
- Environmentally progressive nations (high literacy, environmental laws) more likely
- Nations with heavy industry and low environmental regulation reluctant
- Great powers committed to climate leadership request this from major emitters

---

## ~~Article 10: Special Economic Zone~~ (Removed)

Removed — too much overlap with the Free Port Concession (Article 2). The Free Port already covers the core fantasy of a trade-privileged zone in a specific state.

---

## Article 11: No-Fly Zone / Airspace Control

> **Unbuilt design.** No no-fly-zone article exists (checked against `common/treaty_articles/` on 2026-09-26). The section below is the proposal as written, kept for reference; nothing in it is in the game.

> **Design uncertainty:** This concept may not fit well as a long-term treaty article. No-fly zones are typically short-term military enforcement actions, not standing bilateral agreements. Consider whether this is better modeled as a diplomatic play war goal or a temporary modifier from a peace deal, rather than a treaty article.

### Historical Context
Post-Gulf War no-fly zones over Iraq; NATO enforcement over Bosnia and Libya; Cold War ADIZ (Air Defense Identification Zones). A military power imposes airspace restrictions on another country.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | `strategic_region` |
| **Cost** | 150 |
| **Flags** | `can_be_enforced`, `hostile` |
| **Usage Limit** | `once_per_side_with_same_inputs` |
| **Maintenance** | `target_country` |
| **Unlock Tech** | `military_aviation` or `jet_fighter` (requires air power tech) |

### Effects

**Source modifier** (country under the no-fly zone):
- `country_military_goods_cost_mult = 0.15` — Military costs increase (can't use air assets freely)
- `country_prestige_mult = -0.1` — National humiliation (foreign jets patrol your skies)

**Target modifier** (enforcing power):
- `country_military_goods_cost_mult = 0.1` — Cost of enforcement operations
- `country_prestige_mult = 0.05` — Projection of power

### Design Notes
- This is a prestige/humiliation article more than a mechanically deep one
- Could also reduce `unit_experience_gain_mult` for the source country (can't train air forces)
- Pairs well with Demilitarized Zone — one restricts ground forces, the other restricts air

---

## Article 12: Maritime Exclusion Zone / Territorial Waters

> **Unbuilt design.** No maritime-exclusion article exists (checked against `common/treaty_articles/` on 2026-09-26). The section below is the proposal as written, kept for reference.

> **Design uncertainty:** Maritime exclusion zones are typically either unilateral declarations or part of multilateral international law, not bilateral treaties. This concept may not work well as a two-party agreement. Consider whether it should be reworked as a power bloc principle or a unilateral decision instead.

### Historical Context
Law of the Sea; Exclusive Economic Zones; British blockade of Argentina during the Falklands War; Chinese claims in the South China Sea; Russian claims in the Arctic. A power asserts control over maritime resources and shipping lanes in a strategic region.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `directed` |
| **Required Inputs** | `strategic_region` (ocean/coastal region) |
| **Cost** | 100 |
| **Flags** | `can_be_enforced`, `can_be_renegotiated`, `hostile` |
| **Usage Limit** | `once_per_side_with_same_inputs` |
| **Maintenance** | `target_country` |
| **Unlock Tech** | `ocean_liner` or `modern_navy` |

### Effects

**Source modifier** (country whose waters are restricted):
- `country_prestige_mult = -0.05` — Sovereignty violation
- `state_trade_capacity_mult = -0.1` — Trade disruption in coastal states of that region

**Target modifier** (enforcing naval power):
- `country_prestige_from_navy_power_projection_mult = 0.1` — Naval prestige

The `country_treaty_leverage_generation_add = 200` for maritime dominance goes in the **source** block (the country whose waters are restricted), not here — the engine generates the leverage *against* the modifier's carrier. See the placement rule at the top of this file.

### Design Notes
- The `strategic_region` input makes this geographically meaningful
- Enforcement makes most sense for naval powers (check `navy_power_projection > X`)
- Could tie into fishing/whaling building group throughput for the enforcing power

---

## Article 13: Space Cooperation Treaty

> **Unbuilt design.** No space-cooperation article exists (checked against `common/treaty_articles/` on 2026-09-26). The section below is the proposal as written, kept for reference. (The UN has a space-cooperation vote topic and event, which is unrelated.)

> **Design uncertainty:** This article may not be mechanically interesting enough to justify its own treaty article. The effects are essentially generic tech spread + prestige modifiers. Consider whether the wonder building integration (space elevator/solar collector bonuses) would be enough to make this feel unique, or if the concept is better handled by the existing `science_aid` article.

### Historical Context
International Space Station agreements; Apollo-Soyuz; European Space Agency partnerships; Outer Space Treaty (1967); Artemis Accords. Nations cooperate on space programs for mutual benefit.

### Mechanical Design

| Property | Value |
|---|---|
| **Kind** | `mutual` |
| **Required Inputs** | None |
| **Cost** | 200 |
| **Flags** | `can_be_renegotiated`, `friendly` |
| **Usage Limit** | `once_per_side` |
| **Unlock Tech** | A late-game space technology |
| **Relations** | `relations_progress_per_day = 0.5`, `relations_improvement_max = 40` |

### Effects

**First modifier** (both countries):
- `country_prestige_mult = 0.05` — Prestige from space cooperation
- `country_tech_spread_mult = 0.05` — Technology exchange from joint programs
- `country_military_goods_cost_mult = 0.05` — Cost of space program support (minor)

**Second modifier**: Same as first.

### Integration with Wonder Buildings
If both countries have space elevator or solar collector buildings, could provide bonus throughput or accelerated construction. Check via `on_entry_into_force`:
```
on_entry_into_force = {
    scope:article_options = {
        first_country = {
            any_scope_state = {
                any_scope_building = {
                    OR = {
                        is_building_type = building_space_elevator
                        is_building_type = building_solar_collector
                    }
                }
            }
            # Apply space cooperation bonus modifier
        }
    }
}
```

### AI Design
- `article_ai_usage = { offer request }` — Cooperative, both sides benefit
- Very attractive to technologically advanced nations
- Prestige benefit makes it appealing to Great Powers

---

## Additional Article Ideas (Simple Modifiers, No Complex Scripting)

### Forced Disarmament
Similar to Demilitarized Zone but country-wide: source must reduce military spending. Punitive post-war article.
- `source_modifier`: `country_military_wages_mult = -0.25`, `state_conscription_rate_mult = -0.5`
- Very hostile, high cost, enforceable

### Cultural Exchange Program
Mutual article boosting cultural acceptance between both countries.
- Both sides get: `state_yearly_cultural_acceptance_add = 1`, positive relations
- Friendly, low cost, good for allied nations
- Uses cultural acceptance rather than assimilation — represents mutual appreciation without forcing cultural identity loss

---

## Implementation Checklist (Per Article)

For each article implemented, these files need changes:

### Required Files
1. **`common/treaty_articles/<filename>.txt`** — Article definition (BOM-encoded)
2. **`common/static_modifiers/extra_modifiers.txt`** — Any new state-scoped modifiers applied via `on_entry_into_force`
3. **`localization/english/te_diplomacy_l_english.yml`** — Article loc keys:
   - `<name>:0 "Display Name"`
   - `<name>_desc:0 "Description"`
   - `<name>_effects_desc:0 "• Effect description"`
   - `<name>_article_short_desc:0 "[SOURCE_COUNTRY.GetNameNoFormatting] will ..."`
4. **`localization/english/te_modifiers_l_english.yml`** — Modifier name + desc loc keys (if new modifiers)
5. **`localization/english/te_concepts_l_english.yml`** — If new modifiers are defined in `extra_modifiers.txt`

### Conditional Files (if article uses state input + `on_entry_into_force` state modifiers)
6. **`common/scripted_effects/extra_effects.txt`** — Scripted effects for apply/remove state modifiers (reusable across break/withdrawal)
7. **`common/on_actions/extra_on_actions.txt`** — If periodic effects are needed (e.g., DMZ violation checks)
8. **`common/messages/extra_messages.txt`** — If violation/notification messages are needed
9. **`events/`** — Companion events (violation events, flavor events)

### GUI Files (only if new input types are used)
- Articles using `state`, `company`, `goods`, `law_type`, `strategic_region` — **no GUI changes needed** (already supported)
- Articles using `building_type` + `company` combination — would need GUI updates per the instructions in `copilot-instructions.md`

### After Implementation
- Run `python organize_loc.py` to sort localization
- Verify BOM encoding on all new `.txt` files
- Test in-game: check `debug.log` for parse errors, `error.log` for runtime errors
- If mod state server is running: `POST /reload` to pick up new articles

---

## Monetary articles: Currency Peg, Swap Line, Lender of Last Resort

Monetary policy phases 5a and 6 (`docs/systems/monetary_policy_design.md` §15A.2 and §15C, as shipped in §0.8 and §0.10; `mod_systems/monetary_policy.md` § **Monetary Policy (phase 5)** and **(phase 6)**). Files `common/treaty_articles/110_currency_peg.txt`, `111_swap_line.txt`, `112_lender_of_last_resort.txt`, `113_imposed_currency_peg.txt`, `114_debt_receivership.txt`. The first three are **directed**, `friendly`, `giftable`, `can_be_renegotiated`; the last two are **directed**, `hostile`, `can_be_enforced`, `can_be_renegotiated`, `request`-only. Tech gates are staggered over three eras, not a shared `central_banking` (owner decision 2026-09-21): `currency_peg` at `international_exchange_standards`, `swap_line` at `macroeconomics`, `lender_of_last_resort` at `intergovernmental_organizations`.

**Phase 6 shipped on 2026-09-21** (findings §15B, plan and rulings H1–H7 / L1–L2 / C1–C4 in §15C, record and deviations in §0.10): the swap line became a repayable, capped, single-provider loan drawn only in a *financial* crisis; the guarantee remembers its calls in the cost, the relief, the AI's odds, the cooldown and the signing score; all three friendly articles gained `non_fulfillment = { consequences = withdraw }` on war or expelled diplomats and a `country_treaty_leverage_generation_add` line; and the two hostile articles below were added. **All five leverage lines shipped on the wrong side and were corrected 2026-09-21** — the modifier generates leverage *against* the country whose block carries it, so it now sits on the pegger / coerced pegger / debtor (`source_modifier`) and the swap-line recipient / guarantee ward (`target_modifier`). Values unchanged. The per-pegger prestige fan-out **stays as shipped by ruling (H5)**, and **no scripted AI withdrawal was written** (H6) — the two new score terms lean on the engine's own, which §17 check 22 has still to confirm.

| Article | Source → target | What it does |
|---|---|---|
| `currency_peg` | pegger → anchor | the pegger becomes *anchored* (kind 1): no policy rate of its own, the anchor's rate + 0.5, the anchor's exchange rate, imported credibility, −0.5pp credit standing, and a Peg Confidence that overvaluation drains (crisis `te_peg.2`). The anchor gains a reserve-currency standing cut and prestige, and no obligation. → 200 leverage |
| `imposed_currency_peg` *(hostile)* | pegger → anchor (**source concedes**) | the same anchored state on worse terms: spread **1.0**, **no** −0.5pp standing cut, −10 legitimacy on the pegger, no prestige for the anchor — and *Break the peg* is unavailable, so the way out is the treaty UI the enforce play answers. Demandable only against a country **in default**, by a major power or better that holds a dial. Infamy base 8. → 400 leverage |
| `debt_receivership` *(hostile)* | debtor → receiver (**source concedes**) | externally supervised finances, not a guarantee at gunpoint: the debtor gets the guarantee's relief and pays **0.1% of its GDP a month** to the receiver, −10 legitimacy; its default fires no `te_lolr.1`, because a receiver is a creditor. **Ends itself** twelve months after the debtor holds `scaled_debt < 0.25` out of default. Demandable only against a country **in default**. Infamy base 10. → 500 leverage |
| `swap_line` | provider → recipient | recipient −1pp risk premium, +2 peg confidence a month, orderly hot-money exit in a panic; **drawn on as a loan** (0.1% of recipient GDP a month, provider → recipient) in a *financial* crisis — not merely a war — capped at 2% of recipient GDP, repaid at the same rate out of the crisis and settled in a lump when the line ends. **One provider per recipient.** → 150 leverage |
| `lender_of_last_resort` | guarantor → ward | the ward's debt-load premium halved, imported crashes start shallower; the ward's default fires `te_lolr.1` on the guarantor (honour / renege). **The ward's call counter** then raises the honour cost (to 15%), tapers the relief to nothing by the third default, walks the odds toward Renege and lengthens the cooldown — and counts −20 a call against it at signing. → 300 leverage |

**Pattern worth copying — and the reason these three look empty.** Their `source_modifier` / `target_modifier` blocks carry prestige only. Every monetary term is GDP- or share-scaled (*provider cost = recipient benefit × clamp(recipient GDP ÷ provider GDP)*), which a static treaty block cannot express, so the articles are **markers**: their hooks dispatch `te_monetary_internal.2`, an idempotent discovery that walks the country's in-force treaties (`any_scope_treaty = { any_scope_article = { has_type = X source_country = root } }`), and the monthly monetary update applies three managed scaled modifiers from what it found. The treaty is the source of truth; the hooks only make it prompt.

**Gating.** Symmetric conditions in `possible`; everything directional in `requirement_to_maintain` (the anchor keeps a dial; the provider keeps a national bank; the guarantor is not in default; and, for the swap line, the guarantee and the receivership, `te_mon_full_system`, so an article in force ends with no breach penalty when the banking rule leaves Full, as the pegs already did through the anchor's dial: `mod_systems/banking_cycle.md`, "Full to Simplified mid-game") or `can_ratify` (rank / GDP tests, one peg at a time, one guarantor per ward, one swap-line provider per recipient — the existing-treaty checks use the vanilla `is_renegotiation` / `amended_treaty` guard and only resolve there). **The two hostile articles' pretext is the exception, and is tested twice**: `possible` reads it one way round (ROOT is the prospective source, the conceding pegger or debtor, and `scope:other_country` the imposer), and `can_ratify` repeats it with the named scopes and carries the tooltip. A war goal enforcing an article checks `possible` but not `can_ratify`, so a pretext that `possible` accepted in *either* direction let the defaulted country demand the peg or the receivership of its creditor; corrected 2026-10-13, with `return_cultural_property`, which had copied the pattern.

## Seabed leases: Lease <Basin> Seabed Claims

Seabed claims phase 2 (`docs/superpowers/archive/specs/2026-10-17-seabed-claims-and-panel-design.md` § 4; model `scripts/analysis/seabed_model.py` § LEASES; `mod_systems/global_commons.md` § Global Commons). File `common/treaty_articles/122_seabed_lease.txt`: five **directed** articles, one per basin (`te_seabed_lease_pacific` … `te_seabed_lease_southern`), from one template that `test_seabed_leases.py` holds alike. `required_inputs = { quantity }`, at most the source's own claims there (`quantity_max_value` reads ROOT, the source, as vanilla Money Transfer reads `fixed_income`). Flags `can_be_enforced`, `can_be_renegotiated`, `giftable`; `maintenance_paid_by = target_country`; no price of its own, a Money Transfer the other way being the usual pairing.

- **N is the lease's total**: the licences built on it plus its unused claims. Entry moves up to N of the source's own claims at once; each sharing re-divides them and tops the lease back up from the source's new share, as far as it goes.
- **The hook only dispatches.** `on_entry_into_force` saves the parties and guards the call against the designer's preview pass; `te_seabed_lease_start` marks the lessee and fires the hidden `te_seabed.1` a day later, which reads the article's lessor and `input_quantity` from the lessee's treaties.
- **The treaty is the record.** Each sharing walks the lessee's in-force articles again (`te_seabed_lease_shift_basin`): a lease whose article is gone, whose parties no longer both claim, or whose party is barred from Southern claims, ends there, whatever ended the article. While a lease stands its licences count as the lessor's holdings in the sharing, so the lessee's own share is untouched; after it ends they go on doing so while both countries take part (`te_seabed_lease_past_<basin>`), so re-signing moves nothing onto a third party, and the lessee may then lease the basin's claims again from that lessor only. An in-force article never taken up is adopted at the sharing.
- **Gating.** `possible` is `te_seabed_can_lease = { B }` (ROOT the source, `scope:other_country` the target): both are claimants, the source has own claims there, the target holds no lease in the basin but this source's (so the treaty can be renegotiated) and hasn't relinquished it, and for the Southern article neither is barred by the Antarctic Treaty. `requirement_to_maintain` is `te_seabed_lease_maintained = { B }`.
- **AI.** `article_ai_usage = { offer request }`; `evaluation_chance` reads ROOT only (`te_seabed_ai_lease_offer_value_<basin>`, `_request_value_<basin>`); `proposal_weight` and `wargoal_score_multiplier` are 0 unless the source has claims to lease; `inherent_accept_score` carries `desc` lines for both sides; `contextual_accept_score` weighs the lease's length past five years (pattern C, `te_seabed_ai_lease_length_*`).

---

## Cede Colony

Solar System Colonization, slice 1 (`docs/superpowers/specs/2026-10-25-solar-colonization-holders-and-cession-design.md` § 11; `mod_systems/space_race.md` § Space Race → *The colony record*). File `common/treaty_articles/124_cede_colony.txt`: one **directed** article, `te_cede_colony`, under the Space Race rule's simple and full settings (`sr_colonies_contested_enabled`).

- **The input is a building type.** Each world has a building type that is never built (`building_sr_site_<key>`, `common/buildings/sr_site_buildings_generated.txt`, `potential = { always = no }`), only so the designer can name it: `required_inputs = { building_type }`, as vanilla's `acquire_monopoly_for_company`. `building_type_valid_trigger` (root the source, `scope:input` the candidate) offers only the worlds the source holds (`sr_cede_site_input_valid`, generated). Unverified in game: that the designer lists a never-buildable type, and that `scope:input = bt:<type>` and `input_building_type` compare and read back (the `cede_colony_input` self-check).
- **One-shot and permanent**, as vanilla's `state_transfer`: `cost = 0`, `maintenance_paid_by = source_country`, nothing on withdrawal. A receiver that breaks the treaty inside its binding period pays what vanilla's `state_transfer` charges: 25 infamy and 1 more a year left (at most 50), and 100 relations. Vanilla charges whichever side breaks; here the giver pays nothing (`treaties.md` § One-off articles). `usage_limit = once_per_side_with_same_inputs`: one treaty cedes several colonies, either way.
- **The hook only dispatches.** `on_entry_into_force` saves the parties and guards against the designer's preview pass; `sr_cede_colony_apply` moves the input's world if the source still holds it (`sr_site_transfer_<key>`: the record, the projection onto both, the receiver's entry, the notices).
- **AI.** `treaty_categories = { expansion }`, `article_ai_usage = { offer request }`; `evaluation_chance` reads ROOT only (asks while a space power in the race, offers only a colony held without a programme); `inherent_accept_score`: the giver −10 and minus the world's worth (`sr_cede_ai_input_value`, 20 plus 5 a stage, from `scope:article.input_building_type`), the receiver plus the worth, half without a programme.
- **War goal.** `can_be_enforced`: the seabed lease's `control_any_target_incorporated_state` contestion, maneuvers 5 and infamy 10, flat.

---

## Priority & Dependency Order

| Priority | Article | Complexity | Dependencies |
|---|---|---|---|
| **1** | Demilitarized Zone | Medium | State input, building max level modifiers, companion event |
| **2** | Free Port Concession | Medium | State input, state modifier, tariff testing |
| **3** | Minority Protection | Medium | State input, state modifier |
| **4** | Enforce Privatization | Low | Uses existing `country_force_privatization_bool` |
| **5** | Extradition Treaty | Low | Mutual, simple modifiers, police institution gate |
| **6** | Extraterritoriality | Low-Medium | Country modifiers only, prestige mechanics |
| **7** | Corporate Concessions | Medium | Company input (its own target-side picker), Private Actors' legal basis 4 |
| **8** | Arms Licensing | Medium | Company input, arms company type filter, tech gate |
| **9** | Forced Disarmament | Low-Medium | Country modifiers, hostile/punitive |
| **10** | Cultural Exchange | Low | Mutual, cultural acceptance modifier |
| **11** | Religious Mission Rights | High | `convert_population` periodic effect, on_action integration |
| **12** | Climate Accords | High | Integration with Global Warming JE system, design uncertainty |
| **13** | No-Fly Zone | Low | Strategic region input, design uncertainty |
| **14** | Maritime Exclusion | Low | Strategic region input, design uncertainty |
| **15** | Space Cooperation | Medium | Integration with wonder buildings, design uncertainty |

Simpler articles (Privatization, Extradition, Extraterritoriality, Cultural Exchange) can serve as warm-up implementations. State-targeting articles (DMZ, Free Port, Minority Protection) share common patterns and should be built on a shared scripted effect template. The Religious Mission Rights article requires an `on_yearly_pulse_state` on_action for periodic `convert_population` effects. The Global Warming integration (Climate Accords) is the most complex due to cross-system dependencies. Articles marked with "design uncertainty" may not make it to implementation — they need further evaluation of whether they genuinely add to gameplay.
