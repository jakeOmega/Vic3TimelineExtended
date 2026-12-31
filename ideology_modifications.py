def ministry_constructor(ministry_name, attitude):
    if attitude == "+":
        return [
            ("law_no_" + ministry_name, "neutral"),
            ("law_" + ministry_name, "approve"),
        ]
    elif attitude == "-":
        return [
            ("law_no_" + ministry_name, "approve"),
            ("law_" + ministry_name, "neutral"),
        ]
    elif attitude == "++":
        return [
            ("law_no_" + ministry_name, "disapprove"),
            ("law_" + ministry_name, "strongly_approve"),
        ]
    elif attitude == "--":
        return [
            ("law_no_" + ministry_name, "approve"),
            ("law_" + ministry_name, "strongly_disapprove"),
        ]
    else:
        raise ValueError


def ministry_constructor_typed(ministry_name, types, attitudes):
    attitude_list = [("law_no_" + ministry_name, "neutral")]
    for ministry_type, attitude in zip(types, attitudes):
        if attitude == "+":
            attitude_text = "approve"
        elif attitude == "-":
            attitude_text = "disapprove"
        elif attitude == "++":
            attitude_text = "strongly_approve"
        elif attitude == "--":
            attitude_text = "strongly_disapprove"
        else:
            raise ValueError
        attitude_list.append(
            ("law_" + ministry_type + "_" + ministry_name, attitude_text)
        )
    return attitude_list



def transition_constructor(attitude):
    """Stances on lawgroup_resource_transition (#660), set beside each
    ideology's Ministry of the Environment stance: "+" backs the whole
    transition, "+0" the moratorium but not closing what runs, "-" and "--"
    oppose it, "--" the phaseout strongly."""
    stances = {
        "+": ("neutral", "approve", "approve"),
        "+0": ("neutral", "approve", "neutral"),
        "-": ("approve", "neutral", "disapprove"),
        "--": ("approve", "disapprove", "strongly_disapprove"),
    }
    unrestricted, moratorium, phaseout = stances[attitude]
    return [
        ("law_unrestricted_extraction", unrestricted),
        ("law_fossil_expansion_moratorium", moratorium),
        ("law_managed_fossil_phaseout", phaseout),
    ]


_STANCE_RANK = {
    "strongly_disapprove": -2,
    "disapprove": -1,
    "neutral": 0,
    "approve": 1,
    "strongly_approve": 2,
}
_RANK_STANCE = {rank: stance for stance, rank in _STANCE_RANK.items()}


def neutral_on_locked_default(lines, default, choices):
    """`lines` (a lawgroup's (law, stance) pairs) with `default` at neutral, and
    each law that rated above it but below approve set as `choices` says:
    {law: ("approve" | "neutral", reason)}. "approve" keeps it above the
    default; "neutral" ties it with the default.

    For a movement ideology and a law a country holds from 1836 that nothing
    the movement rates higher can replace in time (NEUTRAL_ON_LOCKED_DEFAULT at
    the end of this file; the rule is in movement_stances.py, the guard
    test_movement_stance_guard.py). `choices` must name exactly those laws, so
    each is decided by hand (the owner, 2026-11-15: a lift to approve only
    where the law's own description makes the approval right, else a tie).
    Every other law keeps its stance, so no two other laws change order. The
    two automation lists of #1824 were built this way by hand. Returns a new
    list: the shared lists the interest groups' ideologies read are never
    changed."""
    floor = _STANCE_RANK[dict(lines)[default]]
    assert floor < 0, (default, lines)
    between = {law for law, stance in lines if law != default and floor < _STANCE_RANK[stance] < 1}
    assert set(choices) == between, (default, sorted(between), sorted(choices))
    out = []
    for law, stance in lines:
        if law == default:
            stance = "neutral"
        elif law in choices:
            stance, why = choices[law]
            assert stance in ("approve", "neutral") and why, (law, choices[law])
        out.append((law, stance))
    return out

anti_privacy_entry = [
    ("law_minimal_privacy_protection", "neutral"),
    ("law_moderate_data_privacy", "disapprove"),
    ("law_strong_privacy_rights", "strongly_disapprove"),
    ("law_intrusive_surveillance", "strongly_approve"),
]
pro_privacy_entry = [
    ("law_minimal_privacy_protection", "neutral"),
    ("law_moderate_data_privacy", "approve"),
    ("law_strong_privacy_rights", "strongly_approve"),
    ("law_intrusive_surveillance", "strongly_disapprove"),
]
trad_privacy_entry = [
    ("law_minimal_privacy_protection", "neutral"),
    ("law_moderate_data_privacy", "disapprove"),
    ("law_strong_privacy_rights", "strongly_disapprove"),
    ("law_intrusive_surveillance", "disapprove"),
]
reform_privacy_entry = [
    ("law_minimal_privacy_protection", "neutral"),
    ("law_moderate_data_privacy", "approve"),
    ("law_strong_privacy_rights", "neutral"),
    ("law_intrusive_surveillance", "disapprove"),
]
extremist_privacy_entry = [
    ("law_minimal_privacy_protection", "strongly_disapprove"),
    ("law_moderate_data_privacy", "strongly_disapprove"),
    ("law_strong_privacy_rights", "strongly_disapprove"),
    ("law_intrusive_surveillance", "strongly_approve"),
]
# Inheritance (spec docs/superpowers/archive/specs/2026-10-08-inheritance-laws-design.md
# §8). Order: Primogeniture & Entail, Customary Inheritance, Forced Heirship,
# Freedom of Testation, State as Universal Heir, Possession by Use. The left
# splits by heir: the communist wants the state to inherit, the anarchist
# wants nobody to. The amendments take their stances from their parent laws.
traditional_inheritance = [
    ("law_primogeniture", "strongly_approve"),
    ("law_partible", "neutral"),
    ("law_equal_inheritance", "disapprove"),
    ("law_free_testation", "disapprove"),
    ("law_state_universal_heir", "strongly_disapprove"),
    ("law_non_inheritable_usage_rights", "strongly_disapprove"),
]
moderate_inheritance = [
    ("law_primogeniture", "disapprove"),
    ("law_partible", "neutral"),
    ("law_equal_inheritance", "neutral"),
    ("law_free_testation", "strongly_approve"),
    ("law_state_universal_heir", "strongly_disapprove"),
    ("law_non_inheritable_usage_rights", "strongly_disapprove"),
]
reform_inheritance = [
    ("law_primogeniture", "disapprove"),
    ("law_partible", "approve"),
    ("law_equal_inheritance", "approve"),
    ("law_free_testation", "neutral"),
    ("law_state_universal_heir", "disapprove"),
    ("law_non_inheritable_usage_rights", "disapprove"),
]
bonapartist_inheritance = [
    ("law_primogeniture", "disapprove"),
    ("law_partible", "neutral"),
    ("law_equal_inheritance", "strongly_approve"),
    ("law_free_testation", "neutral"),
    ("law_state_universal_heir", "disapprove"),
    ("law_non_inheritable_usage_rights", "disapprove"),
]
progressive_inheritance = [
    ("law_primogeniture", "strongly_disapprove"),
    ("law_partible", "neutral"),
    ("law_equal_inheritance", "approve"),
    ("law_free_testation", "disapprove"),
    ("law_state_universal_heir", "approve"),
    ("law_non_inheritable_usage_rights", "approve"),
]
communist_inheritance = [
    ("law_primogeniture", "strongly_disapprove"),
    ("law_partible", "disapprove"),
    ("law_equal_inheritance", "neutral"),
    ("law_free_testation", "strongly_disapprove"),
    ("law_state_universal_heir", "strongly_approve"),
    ("law_non_inheritable_usage_rights", "disapprove"),
]
anarchist_inheritance = [
    ("law_primogeniture", "strongly_disapprove"),
    ("law_partible", "disapprove"),
    ("law_equal_inheritance", "neutral"),
    ("law_free_testation", "strongly_disapprove"),
    ("law_state_universal_heir", "disapprove"),
    ("law_non_inheritable_usage_rights", "strongly_approve"),
]
# The reform movements (2026-10-22): the AI weighs a law change by the movements that want it
# (CHANGE_LAW_POLITICAL_MOVEMENT_FACTOR), and with no stance here nothing pressed a country to leave
# Primogeniture & Entail while the traditionalist movements pressed it to stay. Each strongly disapproves
# of entail. The liberal movements wanted land free to sell and bequeath: the Frankfurt constitution of
# 1849 abolished entails (§170), and Cobden and Bright's "free trade in land" campaign ended in the 1882
# and 1925 Settled Land Acts.
liberal_movement_inheritance = [
    ("law_primogeniture", "strongly_disapprove"),
    ("law_partible", "neutral"),
    ("law_equal_inheritance", "neutral"),
    ("law_free_testation", "approve"),
    ("law_state_universal_heir", "disapprove"),
    ("law_non_inheritable_usage_rights", "disapprove"),
]
# The radicals wanted equal shares, so a father can't make one heir: the Convention's law of 17 Nivose
# Year II (1794) split every estate equally among the children.
radical_movement_inheritance = [
    ("law_primogeniture", "strongly_disapprove"),
    ("law_partible", "neutral"),
    ("law_equal_inheritance", "approve"),
    ("law_free_testation", "disapprove"),
    ("law_state_universal_heir", "neutral"),
    ("law_non_inheritable_usage_rights", "disapprove"),
]
# The socialists split: the Saint-Simonians and the Communist Manifesto (1848) would abolish inheritance,
# the social democrats would divide it and tax it.
socialist_movement_inheritance = [
    ("law_primogeniture", "strongly_disapprove"),
    ("law_partible", "neutral"),
    ("law_equal_inheritance", "approve"),
    ("law_free_testation", "disapprove"),
    ("law_state_universal_heir", "approve"),
    ("law_non_inheritable_usage_rights", "neutral"),
]
# Land reformers want the great estates broken up and farms passed to the children who work them.
land_reform_movement_inheritance = [
    ("law_primogeniture", "strongly_disapprove"),
    ("law_partible", "approve"),
    ("law_equal_inheritance", "approve"),
    ("law_free_testation", "neutral"),
    ("law_state_universal_heir", "disapprove"),
    ("law_non_inheritable_usage_rights", "neutral"),
]
aggressive_rules_of_war = [
    ("law_traditional_rules_of_war", "approve"),
    ("law_war_crimes_forbidden", "neutral"),
    ("law_humanitarian_regulations", "disapprove"),
    ("law_limited_war", "strongly_disapprove"),
    ("law_total_war", "strongly_approve"),
]
moderate_rules_of_war = [
    ("law_traditional_rules_of_war", "neutral"),
    ("law_war_crimes_forbidden", "approve"),
    ("law_humanitarian_regulations", "neutral"),
    ("law_limited_war", "disapprove"),
    ("law_total_war", "disapprove"),
]
# Liberals back both humane statutes strongly: Humanitarian Regulations is the
# trusted partner's law (reputation, treaties). Limited War stays strongly
# approved so their nuclear posture class (Limited War over Total War,
# nd_stance_restraint_full in nuclear_deterrence_triggers.txt) is unchanged.
liberal_rules_of_war = [
    ("law_traditional_rules_of_war", "disapprove"),
    ("law_war_crimes_forbidden", "neutral"),
    ("law_humanitarian_regulations", "strongly_approve"),
    ("law_limited_war", "strongly_approve"),
    ("law_total_war", "strongly_disapprove"),
]
pacifist_rules_of_war = [
    ("law_traditional_rules_of_war", "disapprove"),
    ("law_war_crimes_forbidden", "neutral"),
    ("law_humanitarian_regulations", "approve"),
    ("law_limited_war", "strongly_approve"),
    ("law_total_war", "strongly_disapprove"),
]
# The soldier's code is the traditionalists' own (2026-10-09; was approve).
traditional_rules_of_war = [
    ("law_traditional_rules_of_war", "strongly_approve"),
    ("law_war_crimes_forbidden", "neutral"),
    ("law_humanitarian_regulations", "disapprove"),
    ("law_limited_war", "disapprove"),
    ("law_total_war", "neutral"),
]
# --- lawgroup_monetary_policy stances (monetary_policy_design.md section 13) ---
# The five lists below — advanced_curency, simple_currency, sound_money_currency,
# libertarian_currency and cross_of_gold_currency — are the whole of section
# 13's Part B, and they reach an interest group through whichever ideologies it
# holds, which common/interest_groups/00_*.txt reassigns per country.
#
# SECTION 13 CARRIES A HAND-TRANSCRIBED NET-STANCE TABLE (per IG, per law)
# derived from these five lists plus the per-ideology `modifications` entries
# further down this file. Nothing regenerates it. UPDATE IT WHENEVER ANY OF THIS
# CHANGES: a stance added, removed or re-pointed here, or an ideology gaining or
# losing one of these lists. Two IGs can also cancel each other's stance inside
# one interest group, so read the NET per law across the IG's whole `ideologies`
# block rather than the line you touched.
advanced_curency = [
    ("law_commodity_money", "disapprove"),
    ("law_gold_standard", "neutral"),
    ("law_fiat_currency", "approve"),
    ("law_digital_currency", "strongly_approve"),
    ("law_decentralized_cryptocurrency", "disapprove"),
]
simple_currency = [
    ("law_commodity_money", "neutral"),
    ("law_gold_standard", "approve"),
    ("law_fiat_currency", "disapprove"),
    ("law_digital_currency", "disapprove"),
    ("law_decentralized_cryptocurrency", "disapprove"),
]
# simple_currency with fiat at neutral, for ideology_patriotic (the Petite
# Bourgeoisie and the Armed Forces): savers and officers on fixed pensions back
# gold, but by the time fiat can be enacted (Keynesian Economics) what they
# fear is inflation itself. Section 13 already charges that to them: the high
# and very high inflation bands cost the Petite Bourgeoisie 3 and 5 approval
# and the Armed Forces 2 and 3 (te_inflation_band_high / _very_high), and the
# Petite Bourgeoisie's ideology_meritocratic strongly approves central bank
# independence. Opposing the regime as well counted the same grievance twice
# (owner, 2026-10-05). The Landowners stay against fiat (ideology_paternalistic
# and ideology_hierarchic).
sound_money_currency = [
    ("law_commodity_money", "neutral"),
    ("law_gold_standard", "approve"),
    ("law_fiat_currency", "neutral"),
    ("law_digital_currency", "disapprove"),
    ("law_decentralized_cryptocurrency", "disapprove"),
]
libertarian_currency = [
    ("law_commodity_money", "neutral"),
    ("law_gold_standard", "neutral"),
    ("law_fiat_currency", "disapprove"),
    ("law_digital_currency", "strongly_disapprove"),
    ("law_decentralized_cryptocurrency", "strongly_approve"),
]
# The debtors' side of monetary_policy_design.md section 13 — the Cross of
# Gold. Metallic money is deflationary by construction in this mod (both
# law_commodity_money and law_gold_standard carry the metallic regime pull that
# drags inflation toward zero), so every debtor constituency is against both of
# them and for the unbacked regimes that can be expanded: the mortgaged farmer,
# the worker whose job depends on somebody borrowing, the small manufacturer
# rolling over working capital. Cryptocurrency is hard money wearing new
# clothes — a fixed issue nobody can expand — so it sits with gold, not with
# fiat.
#
# SINGLE STEPS ONLY, on both this list and where simple_currency /
# advanced_curency are reused for section 13. IG_APPROVAL_FROM_LAW_CHANGE is 5
# (10 or 20 for a bigger jump) and lingers 60 months, so a strongly_* stance on
# a law group the player re-enacts several times a campaign is a much louder
# event than the standing +/-1 from IG_APPROVAL_FROM_LAW. Section 13 asks for
# this gently.
cross_of_gold_currency = [
    ("law_commodity_money", "disapprove"),
    ("law_gold_standard", "disapprove"),
    ("law_fiat_currency", "approve"),
    ("law_digital_currency", "approve"),
    ("law_decentralized_cryptocurrency", "disapprove"),
]
pro_secrecy = [
    ("law_informal_government_secrecy", "neutral"),
    ("law_state_secrets", "approve"),
    ("law_freedom_of_information", "disapprove"),
    ("law_open_government", "strongly_disapprove"),
]
anti_secrecy = [
    ("law_informal_government_secrecy", "neutral"),
    ("law_state_secrets", "disapprove"),
    ("law_freedom_of_information", "approve"),
    ("law_open_government", "strongly_approve"),
]
# --- lawgroup_criminal_justice ---
# law_penal_labor_camps is the group's authoritarian end. Each list stances it
# one step harsher than its Punishment-Focused stance, and any list that
# disapproves Punishment-Focused strongly disapproves the camps. The regressive
# list approves the camps but strongly approves Punishment-Focused, so a
# regressive group prefers the ordinary prison and does not push for camps on
# its own. The ideologies that rank the camps above Punishment-Focused, and so
# push a government into them, use the fascist list (camps strongly approved
# over an approved prison: the fascist leader and movement) and the
# authoritarian one (camps approved over a neutral prison: the authoritarian
# leader). test_penal_labor_law.py pins that set, and that every ideology with
# a stance on a Criminal Justice law has one on the camps. The liberal, radical
# and anarchist movements' strong disapproval is how the camps feed those
# movements: enacting a law a movement's ideology disapproves raises its
# activism, and the movement campaigns for repeal.
regressive_criminal_justice = [
    ("law_punishment_focused_criminal_justice", "strongly_approve"),
    ("law_rehabilitation_focused_criminal_justice", "disapprove"),
    ("law_restorative_justice", "neutral"),
    ("law_penal_labor_camps", "approve"),
]
progressive_criminal_justice = [
    ("law_punishment_focused_criminal_justice", "disapprove"),
    ("law_rehabilitation_focused_criminal_justice", "strongly_approve"),
    ("law_restorative_justice", "neutral"),
    ("law_penal_labor_camps", "strongly_disapprove"),
]
moderate_criminal_justice = [
    ("law_punishment_focused_criminal_justice", "disapprove"),
    ("law_rehabilitation_focused_criminal_justice", "neutral"),
    ("law_restorative_justice", "approve"),
    ("law_penal_labor_camps", "strongly_disapprove"),
]
fascist_criminal_justice = [
    ("law_punishment_focused_criminal_justice", "approve"),
    ("law_rehabilitation_focused_criminal_justice", "strongly_disapprove"),
    ("law_restorative_justice", "strongly_disapprove"),
    ("law_penal_labor_camps", "strongly_approve"),
]
authoritarian_criminal_justice = [
    ("law_punishment_focused_criminal_justice", "neutral"),
    ("law_rehabilitation_focused_criminal_justice", "disapprove"),
    ("law_restorative_justice", "disapprove"),
    ("law_penal_labor_camps", "approve"),
]
anti_augmentation = [
    ("law_no_augmentation", "neutral"),
    ("law_unrestricted_augmentation", "strongly_disapprove"),
    ("law_human_purity", "strongly_approve"),
    ("law_medical_augmentation_only", "neutral"),
    ("law_regulated_augmentation_market", "disapprove"),
    ("law_mandatory_augmentation", "strongly_disapprove"),
]
highly_regulated_augmentation = [
    ("law_no_augmentation", "neutral"),
    ("law_unrestricted_augmentation", "strongly_disapprove"),
    ("law_human_purity", "neutral"),
    ("law_medical_augmentation_only", "approve"),
    ("law_regulated_augmentation_market", "strongly_approve"),
    ("law_mandatory_augmentation", "disapprove"),
]
lightly_regulated_augmentation = [
    ("law_no_augmentation", "neutral"),
    ("law_unrestricted_augmentation", "approve"),
    ("law_human_purity", "disapprove"),
    ("law_medical_augmentation_only", "approve"),
    ("law_regulated_augmentation_market", "strongly_approve"),
    ("law_mandatory_augmentation", "disapprove"),
]
unregulated_augmentation = [
    ("law_no_augmentation", "neutral"),
    ("law_unrestricted_augmentation", "strongly_approve"),
    ("law_human_purity", "strongly_disapprove"),
    ("law_medical_augmentation_only", "disapprove"),
    ("law_regulated_augmentation_market", "neutral"),
    ("law_mandatory_augmentation", "disapprove"),
]
medical_augmentation = [
    ("law_no_augmentation", "neutral"),
    ("law_unrestricted_augmentation", "disapprove"),
    ("law_human_purity", "disapprove"),
    ("law_medical_augmentation_only", "strongly_approve"),
    ("law_regulated_augmentation_market", "approve"),
    ("law_mandatory_augmentation", "strongly_disapprove"),
]
militarist_augmentation = [
    ("law_no_augmentation", "neutral"),
    ("law_unrestricted_augmentation", "neutral"),
    ("law_human_purity", "strongly_disapprove"),
    ("law_medical_augmentation_only", "disapprove"),
    ("law_regulated_augmentation_market", "neutral"),
    ("law_mandatory_augmentation", "strongly_approve"),
]
populist_augmentation = [
    ("law_no_augmentation", "neutral"),
    ("law_unrestricted_augmentation", "disapprove"),
    ("law_human_purity", "strongly_approve"),
    ("law_medical_augmentation_only", "strongly_approve"),
    ("law_regulated_augmentation_market", "approve"),
    ("law_mandatory_augmentation", "strongly_disapprove"),
]
extremist_augmentation = [
    ("law_no_augmentation", "neutral"),
    ("law_unrestricted_augmentation", "strongly_disapprove"),
    ("law_human_purity", "strongly_approve"),
    ("law_medical_augmentation_only", "strongly_disapprove"),
    ("law_regulated_augmentation_market", "strongly_disapprove"),
    ("law_mandatory_augmentation", "strongly_approve"),
]
strict_ip_laws = [
    ("law_no_ip_protection", "disapprove"),
    ("law_creative_commons", "neutral"),
    ("law_traditional_ip_protection", "approve"),
    ("law_strict_ip_protection", "strongly_approve"),
    ("law_open_source_innovation", "disapprove"),
    ("law_state_intellectual_property", "disapprove"),
]
moderate_ip_laws = [
    ("law_no_ip_protection", "disapprove"),
    ("law_creative_commons", "neutral"),
    ("law_traditional_ip_protection", "strongly_approve"),
    ("law_strict_ip_protection", "approve"),
    ("law_open_source_innovation", "neutral"),
    ("law_state_intellectual_property", "disapprove"),
]
loose_ip_laws = [
    ("law_no_ip_protection", "neutral"),
    ("law_creative_commons", "strongly_approve"),
    ("law_traditional_ip_protection", "disapprove"),
    ("law_strict_ip_protection", "disapprove"),
    ("law_open_source_innovation", "approve"),
    ("law_state_intellectual_property", "neutral"),
]
communal_ip_laws = [
    ("law_no_ip_protection", "approve"),
    ("law_creative_commons", "neutral"),
    ("law_traditional_ip_protection", "disapprove"),
    ("law_strict_ip_protection", "disapprove"),
    ("law_open_source_innovation", "strongly_approve"),
    ("law_state_intellectual_property", "approve"),
]
state_ip_laws = [
    ("law_no_ip_protection", "disapprove"),
    ("law_creative_commons", "disapprove"),
    ("law_traditional_ip_protection", "neutral"),
    ("law_strict_ip_protection", "disapprove"),
    ("law_open_source_innovation", "disapprove"),
    ("law_state_intellectual_property", "strongly_approve"),
]
lgbtq_hate = [
    ("law_active_persecution", "strongly_approve"),
    ("law_legal_limbo", "approve"),
    ("law_basic_protections", "neutral"),
    ("law_comprehensive_rights", "disapprove"),
    ("law_full_equality_and_protection", "strongly_disapprove"),
]
lgbtq_dislike = [
    ("law_active_persecution", "approve"),
    ("law_legal_limbo", "neutral"),
    ("law_basic_protections", "disapprove"),
    ("law_comprehensive_rights", "disapprove"),
    ("law_full_equality_and_protection", "strongly_disapprove"),
]
lgbtq_indifference = [
    ("law_active_persecution", "disapprove"),
    ("law_legal_limbo", "approve"),
    ("law_basic_protections", "neutral"),
    ("law_comprehensive_rights", "disapprove"),
    ("law_full_equality_and_protection", "strongly_disapprove"),
]
lgbtq_like = [
    ("law_active_persecution", "disapprove"),
    ("law_legal_limbo", "neutral"),
    ("law_basic_protections", "approve"),
    ("law_comprehensive_rights", "strongly_approve"),
    ("law_full_equality_and_protection", "approve"),
]
lgbtq_love = [
    ("law_active_persecution", "strongly_disapprove"),
    ("law_legal_limbo", "disapprove"),
    ("law_basic_protections", "neutral"),
    ("law_comprehensive_rights", "approve"),
    ("law_full_equality_and_protection", "strongly_approve"),
]
minority_hate = [
    ("law_minority_rights_violent_hostility", "strongly_approve"),
    ("law_minority_rights_ghettoization", "approve"),
    ("law_minority_rights_cultural_assimilation", "disapprove"),
    ("law_minority_rights_discrimination", "neutral"),
    ("law_minority_rights_indifference", "disapprove"),
    ("law_minority_rights_protection", "strongly_disapprove"),
    ("law_minority_rights_affirmative_action", "strongly_disapprove"),
]
minority_dislike = [
    ("law_minority_rights_violent_hostility", "approve"),
    ("law_minority_rights_ghettoization", "strongly_approve"),
    ("law_minority_rights_cultural_assimilation", "approve"),
    ("law_minority_rights_discrimination", "strongly_approve"),
    ("law_minority_rights_indifference", "neutral"),
    ("law_minority_rights_protection", "disapprove"),
    ("law_minority_rights_affirmative_action", "strongly_disapprove"),
]
minority_like = [
    ("law_minority_rights_violent_hostility", "strongly_disapprove"),
    ("law_minority_rights_ghettoization", "disapprove"),
    ("law_minority_rights_cultural_assimilation", "neutral"),
    ("law_minority_rights_discrimination", "disapprove"),
    ("law_minority_rights_indifference", "approve"),
    ("law_minority_rights_protection", "approve"),
    ("law_minority_rights_affirmative_action", "neutral"),
]
# A cultural minority's first three pluralist ideologies (the review of 2026-12-04): minority_like with Affirmative
# Action approved, so the broadest minority law is one the movement wants above the narrower ones it already rates
# approve, and a Private Actors organization of a minority in a country at Protection may ask for it (its Demand counts
# only on a broader law: private_actors_config.ORG_DEMAND_LADDERS). The fourth's is minority_love.
minority_pluralist = [
    ("law_minority_rights_violent_hostility", "strongly_disapprove"),
    ("law_minority_rights_ghettoization", "disapprove"),
    ("law_minority_rights_cultural_assimilation", "neutral"),
    ("law_minority_rights_discrimination", "disapprove"),
    ("law_minority_rights_indifference", "approve"),
    ("law_minority_rights_protection", "approve"),
    ("law_minority_rights_affirmative_action", "approve"),
]
minority_love = [
    ("law_minority_rights_violent_hostility", "strongly_disapprove"),
    ("law_minority_rights_ghettoization", "strongly_disapprove"),
    ("law_minority_rights_cultural_assimilation", "disapprove"),
    ("law_minority_rights_discrimination", "disapprove"),
    ("law_minority_rights_indifference", "neutral"),
    ("law_minority_rights_protection", "approve"),
    ("law_minority_rights_affirmative_action", "strongly_approve"),
]
# --- Financial regulation opinion sets for new banking laws ---

finreg_laissez_faire = [
    ("law_unregulated_banking", "strongly_approve"),
    ("law_free_mutual_banking", "approve"),
    ("law_universal_banking_light_prudence", "approve"),
    ("law_prudential_narrow_banking", "disapprove"),
    ("law_directed_credit_development_banks", "strongly_disapprove"),
    ("law_central_bank_independence", "approve"),
    ("law_state_owned_banking", "strongly_disapprove"),
]

finreg_market_liberal = [
    ("law_unregulated_banking", "neutral"),
    ("law_free_mutual_banking", "approve"),
    ("law_universal_banking_light_prudence", "approve"),
    ("law_prudential_narrow_banking", "disapprove"),
    ("law_directed_credit_development_banks", "disapprove"),
    ("law_central_bank_independence", "strongly_approve"),
    ("law_state_owned_banking", "strongly_disapprove"),
]

finreg_liberal = [
    ("law_unregulated_banking", "disapprove"),
    ("law_free_mutual_banking", "neutral"),
    ("law_universal_banking_light_prudence", "neutral"),
    ("law_prudential_narrow_banking", "approve"),
    ("law_directed_credit_development_banks", "disapprove"),
    ("law_central_bank_independence", "strongly_approve"),
    ("law_state_owned_banking", "disapprove"),
]

finreg_social_dem = [
    ("law_unregulated_banking", "strongly_disapprove"),
    ("law_free_mutual_banking", "neutral"),
    ("law_universal_banking_light_prudence", "disapprove"),
    ("law_prudential_narrow_banking", "strongly_approve"),
    ("law_directed_credit_development_banks", "approve"),
    ("law_central_bank_independence", "strongly_approve"),
    ("law_state_owned_banking", "neutral"),
]

finreg_socialist = [
    ("law_unregulated_banking", "strongly_disapprove"),
    ("law_free_mutual_banking", "approve"),
    ("law_universal_banking_light_prudence", "disapprove"),
    ("law_prudential_narrow_banking", "approve"),
    ("law_directed_credit_development_banks", "strongly_approve"),
    ("law_central_bank_independence", "neutral"),
    ("law_state_owned_banking", "approve"),
]

finreg_communist = [
    ("law_unregulated_banking", "strongly_disapprove"),
    ("law_free_mutual_banking", "disapprove"),
    ("law_universal_banking_light_prudence", "strongly_disapprove"),
    ("law_prudential_narrow_banking", "approve"),
    ("law_directed_credit_development_banks", "approve"),
    ("law_central_bank_independence", "strongly_disapprove"),
    ("law_state_owned_banking", "strongly_approve"),
]

finreg_anarchist = [
    ("law_unregulated_banking", "approve"),
    ("law_free_mutual_banking", "strongly_approve"),
    ("law_universal_banking_light_prudence", "disapprove"),
    ("law_prudential_narrow_banking", "strongly_disapprove"),
    ("law_directed_credit_development_banks", "strongly_disapprove"),
    ("law_central_bank_independence", "strongly_disapprove"),
    ("law_state_owned_banking", "strongly_disapprove"),
]

finreg_paternalistic = [
    ("law_unregulated_banking", "neutral"),
    ("law_free_mutual_banking", "disapprove"),
    ("law_universal_banking_light_prudence", "approve"),
    ("law_prudential_narrow_banking", "strongly_approve"),
    ("law_directed_credit_development_banks", "neutral"),
    ("law_central_bank_independence", "approve"),
    ("law_state_owned_banking", "disapprove"),
]

finreg_fascist = [
    ("law_unregulated_banking", "neutral"),
    ("law_free_mutual_banking", "strongly_disapprove"),
    ("law_universal_banking_light_prudence", "approve"),
    ("law_prudential_narrow_banking", "disapprove"),
    ("law_directed_credit_development_banks", "strongly_approve"),
    ("law_central_bank_independence", "neutral"),
    ("law_state_owned_banking", "approve"),
]

finreg_populist = [
    ("law_unregulated_banking", "disapprove"),
    ("law_free_mutual_banking", "approve"),
    ("law_universal_banking_light_prudence", "neutral"),
    ("law_prudential_narrow_banking", "approve"),
    ("law_directed_credit_development_banks", "strongly_approve"),
    ("law_central_bank_independence", "neutral"),
    ("law_state_owned_banking", "approve"),
]

finreg_meritocratic = [
    ("law_unregulated_banking", "neutral"),
    ("law_free_mutual_banking", "neutral"),
    ("law_universal_banking_light_prudence", "approve"),
    ("law_prudential_narrow_banking", "approve"),
    ("law_directed_credit_development_banks", "disapprove"),
    ("law_central_bank_independence", "strongly_approve"),
    ("law_state_owned_banking", "disapprove"),
]

language_traditionalist = [
    ("law_local_vernacular", "approve"),
    ("law_civic_monolingualism", "neutral"),
    ("law_multilingual_federalism", "disapprove"),
    ("law_linguistic_purity", "approve"),
    ("law_state_led_language_reform", "disapprove"),
    ("law_ubiquitous_translation", "disapprove"),
]

language_assimilationist = [
    ("law_local_vernacular", "disapprove"),
    ("law_civic_monolingualism", "strongly_approve"),
    ("law_multilingual_federalism", "disapprove"),
    (
        "law_linguistic_purity",
        "disapprove",
    ),  # moderate assimilationists dislike coercion
    ("law_state_led_language_reform", "approve"),
    ("law_ubiquitous_translation", "disapprove"),
]

language_ethno_nationalist = [
    ("law_local_vernacular", "neutral"),
    ("law_civic_monolingualism", "approve"),
    ("law_multilingual_federalism", "strongly_disapprove"),
    ("law_linguistic_purity", "strongly_approve"),
    ("law_state_led_language_reform", "approve"),
    ("law_ubiquitous_translation", "strongly_disapprove"),
]

language_pluralist = [
    ("law_local_vernacular", "neutral"),
    ("law_civic_monolingualism", "neutral"),
    ("law_multilingual_federalism", "strongly_approve"),
    ("law_linguistic_purity", "strongly_disapprove"),
    ("law_state_led_language_reform", "approve"),
    ("law_ubiquitous_translation", "approve"),
]

language_reformist = [
    ("law_local_vernacular", "disapprove"),
    ("law_civic_monolingualism", "approve"),
    ("law_multilingual_federalism", "approve"),
    ("law_linguistic_purity", "disapprove"),
    ("law_state_led_language_reform", "strongly_approve"),
    ("law_ubiquitous_translation", "approve"),
]

language_technologist = [
    ("law_local_vernacular", "disapprove"),
    ("law_civic_monolingualism", "neutral"),
    ("law_multilingual_federalism", "approve"),
    ("law_linguistic_purity", "strongly_disapprove"),
    ("law_state_led_language_reform", "approve"),
    ("law_ubiquitous_translation", "strongly_approve"),
]

antitrust_laissez_faire = [
    ("law_guilds_chartered_monopolies", "neutral"),
    ("law_freedom_of_contract", "strongly_approve"),
    ("law_trust_busting", "disapprove"),
    ("law_regulated_utilities", "disapprove"),
    ("law_dirigisme", "disapprove"),
    ("law_command_cooperative_economy", "strongly_disapprove"),
]

antitrust_ordoliberal = [
    ("law_guilds_chartered_monopolies", "disapprove"),
    ("law_freedom_of_contract", "neutral"),
    ("law_trust_busting", "approve"),
    ("law_regulated_utilities", "approve"),
    ("law_dirigisme", "disapprove"),
    ("law_command_cooperative_economy", "strongly_disapprove"),
]

antitrust_dirigiste = [
    ("law_guilds_chartered_monopolies", "neutral"),
    ("law_freedom_of_contract", "disapprove"),
    ("law_trust_busting", "disapprove"),
    ("law_regulated_utilities", "approve"),
    ("law_dirigisme", "strongly_approve"),
    ("law_command_cooperative_economy", "disapprove"),
]

antitrust_command_coop = [
    ("law_guilds_chartered_monopolies", "disapprove"),
    ("law_freedom_of_contract", "strongly_disapprove"),
    ("law_trust_busting", "neutral"),
    ("law_regulated_utilities", "approve"),
    ("law_dirigisme", "disapprove"),
    ("law_command_cooperative_economy", "strongly_approve"),
]

antitrust_corporatist_nat = [
    ("law_guilds_chartered_monopolies", "neutral"),
    ("law_freedom_of_contract", "disapprove"),
    ("law_trust_busting", "neutral"),
    ("law_regulated_utilities", "approve"),
    ("law_dirigisme", "approve"),
    ("law_command_cooperative_economy", "strongly_disapprove"),
]

antitrust_traditional = [
    ("law_guilds_chartered_monopolies", "approve"),
    ("law_freedom_of_contract", "disapprove"),
    ("law_trust_busting", "disapprove"),
    ("law_regulated_utilities", "neutral"),
    ("law_dirigisme", "approve"),
    ("law_command_cooperative_economy", "disapprove"),
]

# Army Model: Private Military Contractors attitudes
pmc_strongly_approve = [("law_private_military_contractors", "strongly_approve")]
pmc_approve = [("law_private_military_contractors", "approve")]
pmc_disapprove = [("law_private_military_contractors", "disapprove")]
pmc_strongly_disapprove = [("law_private_military_contractors", "strongly_disapprove")]

# Policing: Private Policing (#628). Only Corpocrat and Corporate Rule favour
# it (common/ideologies/extra_ideologies.txt); market ideologies are left
# neutral. The left opposes a force hired by property owners, paternalists the
# local notables' constabularies it displaces, nationalists and militarists any
# force outside the state's monopoly
# (docs/superpowers/archive/specs/2026-10-04-policing-laws-design.md). An ideology the
# Policing block is new to also states the four base-game police laws.
private_policing_disapprove = [("law_private_policing", "disapprove")]
private_policing_strongly_disapprove = [("law_private_policing", "strongly_disapprove")]

# Navy Model: Littoral Defense + Auxiliary Fleet attitudes (paired)
navy_pacifist = [
    ("law_littoral_defense", "strongly_approve"),
    ("law_auxiliary_fleet", "strongly_disapprove"),
]
navy_defensive = [
    ("law_littoral_defense", "approve"),
    ("law_auxiliary_fleet", "disapprove"),
]
navy_imperialist = [
    ("law_littoral_defense", "disapprove"),
    ("law_auxiliary_fleet", "approve"),
]
navy_jingoist = [
    ("law_littoral_defense", "strongly_disapprove"),
    ("law_auxiliary_fleet", "strongly_approve"),
]


# --- lawgroup_judiciary (docs/superpowers/archive/specs/2026-10-17-judiciary-design.md § 7) ---
# Every list names all six laws, in file order (the ideology_lawgroup audit;
# test_judiciary.py). Applied to the vanilla ideologies in JUDICIARY_STANCES by
# the loop after `modifications`; the mod's own ideologies carry the same
# lists by hand in extra_ideologies.txt.
_JUDICIARY_LAWS = (
    "law_executive_tribunals",
    "law_religious_courts",
    "law_statutory_courts",
    "law_constitutional_review",
    "law_judicial_supremacy",
    "law_algorithmic_jurisprudence",
)
_STANCE_CODES = {
    "++": "strongly_approve",
    "+": "approve",
    "0": "neutral",
    "-": "disapprove",
    "--": "strongly_disapprove",
}


def judiciary_constructor(*codes):
    """Six stance codes, in _JUDICIARY_LAWS order, as (law, stance) pairs."""
    assert len(codes) == len(_JUDICIARY_LAWS)
    return [(law, _STANCE_CODES[code]) for law, code in zip(_JUDICIARY_LAWS, codes)]


JUDICIARY_LISTS = {
    #                                    Exec  Rel   Stat  Const Supr  Algo
    "absolutist": judiciary_constructor("++", "0", "-", "--", "--", "0"),
    "traditional": judiciary_constructor("+", "0", "+", "-", "--", "-"),
    "religious": judiciary_constructor("0", "++", "-", "-", "--", "--"),
    "liberal": judiciary_constructor("--", "-", "+", "++", "0", "-"),
    "anticlerical": judiciary_constructor("--", "--", "+", "++", "0", "-"),
    "market": judiciary_constructor("-", "-", "+", "++", "-", "+"),
    "rights": judiciary_constructor("--", "--", "0", "+", "++", "-"),
    # Taff Vale, Lochner and the labour injunctions: wary of strong courts.
    "labour": judiciary_constructor("-", "-", "++", "0", "-", "0"),
    # The people's representatives have the last word (Jackson and
    # Worcester v. Georgia, 1832).
    "populist": judiciary_constructor("0", "0", "++", "-", "--", "-"),
    "vanguard": judiciary_constructor("++", "--", "-", "--", "--", "+"),
    "technocratic": judiciary_constructor("-", "--", "+", "+", "-", "++"),
}

JUDICIARY_STANCES = {
    **{k: "absolutist" for k in (
        "ideology_loyalist", "ideology_authoritarian", "ideology_military_absolutist",
        "ideology_reactionary", "ideology_reactionary_movement", "ideology_royalist_movement",
        "ideology_absolutist_movement",
    )},
    **{k: "traditional" for k in (
        "ideology_paternalistic", "ideology_hierarchic", "ideology_patriarchal", "ideology_patriotic",
        "ideology_jingoist", "ideology_royalist", "ideology_legitimist", "ideology_bonapartist",
    )},
    **{k: "religious" for k in (
        "ideology_pious", "ideology_moralist", "ideology_theocrat", "ideology_papal_paternalistic",
        "ideology_buddhist_moralist", "ideology_hindu_moralist", "ideology_hindu_moralist_british_india",
        "ideology_sikh_moralist", "ideology_shinto_moralist", "ideology_papal_moralist",
        "ideology_montenegrin_moralist", "ideology_orthodox_patriarch",
        "ideology_oriental_orthodox_patriarch", "ideology_russian_patriarch",
    )},
    **{k: "liberal" for k in (
        "ideology_liberal", "ideology_liberal_leader", "ideology_republican", "ideology_republican_leader",
        "ideology_individualist", "ideology_constitutionalist", "ideology_liberal_movement",
    )},
    "ideology_anti_clerical": "anticlerical",
    **{k: "market" for k in ("ideology_laissez_faire", "ideology_plutocratic", "ideology_market_liberal")},
    **{k: "rights" for k in (
        "ideology_liberal_modern", "ideology_egalitarian_modern", "ideology_humanitarian", "ideology_feminist",
    )},
    **{k: "labour" for k in (
        "ideology_proletarian", "ideology_egalitarian", "ideology_communist", "ideology_state_socialist",
        "ideology_socialist_movement",
    )},
    **{k: "populist" for k in ("ideology_populist", "ideology_agrarian", "ideology_jacksonian_democrat")},
    **{k: "vanguard" for k in (
        "ideology_communist_leader", "ideology_communist_movement", "ideology_vanguardist",
        "ideology_revolutionary_socialist_movement", "ideology_fascist", "ideology_fascist_movement",
    )},
    **{k: "technocratic" for k in ("ideology_technocratic", "ideology_positivist", "ideology_meritocratic")},
}


# --- lawgroup_automation_policy (era 13 spec § 7.1) ---
# Every list names all four laws, in file order (the ideology_lawgroup audit;
# test_automation_policy.py). Applied to the vanilla ideologies in
# AUTOMATION_STANCES by the loop after `modifications`; the mod's own
# ideologies (Corporate, Optimist Transhumanist) carry theirs by hand in
# extra_ideologies.txt. The Trade Unions' proletarian and populist ideologies
# back Human Labor Quotas; the Industrialists' plutocratic, laissez-faire and
# individualist ones back Unrestricted Automation.
_AUTOMATION_LAWS = (
    "law_unrestricted_automation",
    "law_robot_tax",
    "law_human_labor_quotas",
    "law_automation_dividend",
)


def automation_constructor(*codes):
    """Four stance codes, in _AUTOMATION_LAWS order, as (law, stance) pairs."""
    assert len(codes) == len(_AUTOMATION_LAWS)
    return [(law, _STANCE_CODES[code]) for law, code in zip(_AUTOMATION_LAWS, codes)]


AUTOMATION_LISTS = {
    #                                         Unres Tax  Quota Divid
    # Owners put machines to work as they see fit.
    "free": automation_constructor("++", "-", "--", "-"),
    # Markets first, without the owners' fervor.
    "market": automation_constructor("+", "0", "-", "-"),
    # Keep the machines and tax them: the reforming middle.
    "tax": automation_constructor("0", "+", "-", "0"),
    # Efficiency and national strength: machines over make-work.
    "technocratic": automation_constructor("+", "+", "--", "0"),
    # Work is what the movement defends.
    "labor": automation_constructor("-", "+", "++", "0"),
    # Work as a moral and social order: the church, the land, the old ways.
    "traditional": automation_constructor("0", "0", "+", "-"),
    # Share what the machines make.
    "welfare": automation_constructor("-", "+", "0", "+"),
    # The machines belong to everyone.
    "socialist": automation_constructor("--", "0", "0", "++"),
}
# The movement ideologies below take these lists too, then
# NEUTRAL_ON_LOCKED_DEFAULT (end of file) makes each neutral on Unrestricted
# Automation: every country holds it from 1836 until Industrial Robotics (era
# 8; Humanoid Robotics, era 11, until 2026-11-20), so a movement's stance on it
# is activism no law can answer. The labor and socialist movements, the two
# vanilla's Reform or Revolution entry reads, were the first (#1824: labor
# 0/+/++/+, socialists 0/+/+/++); the interest groups' ideologies keep the
# lists as they are.

AUTOMATION_STANCES = {
    **{k: "free" for k in ("ideology_plutocratic", "ideology_laissez_faire", "ideology_market_liberal")},
    **{k: "market" for k in (
        "ideology_individualist", "ideology_meritocratic", "ideology_liberal", "ideology_liberal_movement",
    )},
    **{k: "tax" for k in ("ideology_liberal_modern", "ideology_reformer", "ideology_corporatist")},
    **{k: "technocratic" for k in ("ideology_technocratic", "ideology_positivist", "ideology_jingoist")},
    **{k: "labor" for k in (
        "ideology_proletarian", "ideology_populist", "ideology_labor_movement", "ideology_fascist",
        "ideology_fascist_movement",
    )},
    **{k: "traditional" for k in (
        "ideology_pious", "ideology_moralist", "ideology_agrarian", "ideology_paternalistic",
        "ideology_traditionalist", "ideology_reactionary",
    )},
    **{k: "welfare" for k in (
        "ideology_state_socialist", "ideology_egalitarian", "ideology_egalitarian_modern", "ideology_radical",
        "ideology_radical_movement", "ideology_humanitarian",
    )},
    **{k: "socialist" for k in (
        "ideology_communist", "ideology_socialist_movement", "ideology_communist_leader",
        "ideology_communist_movement", "ideology_vanguardist", "ideology_revolutionary_socialist_movement",
        "ideology_anarchist", "ideology_anarchist_movement", "ideology_utopian",
    )},
}

# --- lawgroup_bodily_autonomy (era 13 spec § 7.1; common/laws/te_bodily_autonomy_laws.txt) ---
# Every list names every law, in file order. Natural Form is neutral in all of
# them: every country holds it from 1836 until era 12, so a stance on it would
# move approval for two centuries with nothing to enact against it. A group
# that wants Natural Form shows it by opposing the other laws. Applied to the
# vanilla ideologies in BODILY_AUTONOMY_STANCES by the loop after
# `modifications`; the mod's own ideologies carry the same lists by hand in
# extra_ideologies.txt. Clade Citizenship (Self-Directed Evolution, era 13) is
# the fourth law. A group backs enacting a law only when its stance on it is
# higher than on the law in force, so no list here that strongly approves of
# Morphological Freedom can back the step on to Clade Citizenship: the
# transhumanists (extra_ideologies.txt) rank it above Morphological Freedom
# and carry that step, and the "developmental" ideologies (technocratic,
# positivist, meritocratic, modernizer; split from "regulated" on 2026-11-24,
# when the law took the safer work and the space colonies' growth from its
# technology) approve of it for what it does: a group that only tolerates
# Morphological Freedom backs moving on from it. Prescribed Form (owner, 2026-11-04), the state's
# standard body, is the fifth: the fascist and ethno-nationalist ideologies
# carry it ("uniform"), the statist ones approve ("statist"), the Devout
# want the body as given, not as the state makes it, and every group that
# values self-expression strongly disapproves.
_BODILY_AUTONOMY_LAWS = (
    "law_natural_form",
    "law_licensed_modification",
    "law_morphological_freedom",
    "law_clade_citizenship",
    "law_prescribed_form",
)


def bodily_autonomy_constructor(*codes):
    """One stance code per law, in _BODILY_AUTONOMY_LAWS order, as (law, stance) pairs."""
    assert len(codes) == len(_BODILY_AUTONOMY_LAWS)
    return [(law, _STANCE_CODES[code]) for law, code in zip(_BODILY_AUTONOMY_LAWS, codes)]


BODILY_AUTONOMY_LISTS = {
    #                                                 Natural Licensed Freedom Clade Prescribed
    # The body as given (or as God made it): the Devout, the Rural Folk. Not
    # as the state makes it either.
    "traditional": bodily_autonomy_constructor("0", "-", "--", "--", "-"),
    # One people, one form: the fascist and ethno-nationalist ideologies,
    # traditional on the other laws.
    "uniform": bodily_autonomy_constructor("0", "-", "--", "--", "++"),
    # Order and uniformity first: tolerate a licensed trade, not a right, and
    # least of all citizens who are no longer built like the rest. A standard
    # the state sets is more than order asks for.
    "cautious": bodily_autonomy_constructor("0", "0", "-", "--", "0"),
    # The cautious view, with a state that sets the standard itself.
    "statist": bodily_autonomy_constructor("0", "0", "-", "--", "+"),
    # Safety and standards: licensed clinics, publicly overseen; a body plan of
    # one's own is past what any standard covers, and so is one body for all.
    "regulated": bodily_autonomy_constructor("0", "+", "0", "-", "-"),
    # The regulated view on the first three laws, but a people built for the
    # work and for other worlds is progress: they follow capability.
    "developmental": bodily_autonomy_constructor("0", "+", "0", "+", "-"),
    # A person's body is their own to express: the Intelligentsia.
    "liberal": bodily_autonomy_constructor("0", "+", "++", "++", "--"),
    # No license needed to own oneself.
    "libertarian": bodily_autonomy_constructor("0", "-", "++", "++", "--"),
}

BODILY_AUTONOMY_STANCES = {
    **{k: "traditional" for k in (
        "ideology_pious", "ideology_moralist", "ideology_theocrat", "ideology_papal_paternalistic",
        "ideology_buddhist_moralist", "ideology_hindu_moralist", "ideology_hindu_moralist_british_india",
        "ideology_sikh_moralist", "ideology_shinto_moralist", "ideology_papal_moralist",
        "ideology_montenegrin_moralist", "ideology_orthodox_patriarch",
        "ideology_oriental_orthodox_patriarch", "ideology_russian_patriarch", "ideology_confucian",
        "ideology_ibadi_imamate", "ideology_ibadi_shura", "ideology_heavenly_kingdom_theocratic",
        "ideology_patriarchal", "ideology_patriarchal_suffrage", "ideology_traditionalist",
        "ideology_traditionalist_movement", "ideology_reactionary", "ideology_reactionary_movement",
        "ideology_integralist", "ideology_integralist_movement", "ideology_agrarian",
        "ideology_agrarian_jeffersonian", "ideology_isolationist",
    )},
    **{k: "uniform" for k in (
        "ideology_fascist", "ideology_fascist_movement", "ideology_ethno_nationalist",
        "ideology_ethno_nationalist_movement",
    )},
    **{k: "cautious" for k in (
        "ideology_paternalistic", "ideology_hierarchic", "ideology_republican_paternalistic",
        "ideology_scholar_paternalistic", "ideology_junker_paternalistic", "ideology_particularist",
        "ideology_patriotic", "ideology_loyalist", "ideology_populist", "ideology_proletarian",
        "ideology_communist_leader",
    )},
    **{k: "statist" for k in (
        "ideology_jingoist", "ideology_jingoist_leader", "ideology_authoritarian", "ideology_vanguardist",
    )},
    **{k: "regulated" for k in (
        "ideology_egalitarian", "ideology_communist", "ideology_state_socialist", "ideology_reformer",
        "ideology_plutocratic",
    )},
    **{k: "developmental" for k in (
        "ideology_technocratic", "ideology_positivist", "ideology_meritocratic", "ideology_modernizer",
    )},
    **{k: "liberal" for k in (
        "ideology_liberal", "ideology_liberal_modern", "ideology_liberal_leader", "ideology_liberal_movement",
        "ideology_anti_clerical", "ideology_republican", "ideology_republican_leader", "ideology_radical",
        "ideology_radical_movement", "ideology_egalitarian_modern", "ideology_humanitarian",
        "ideology_humanitarian_royalist", "ideology_feminist", "ideology_feminist_ig",
        "ideology_feminist_movement",
    )},
    **{k: "libertarian" for k in (
        "ideology_laissez_faire", "ideology_individualist", "ideology_market_liberal", "ideology_anarchist",
        "ideology_anarchist_movement",
    )},
}

# --- lawgroup_childrens_rights (common/laws/te_childrens_rights_laws.txt) ---
# Compulsory Secondary Education (#629), for every vanilla ideology with a view on the group. The reformers who only
# approve of primary school want this more, so that someone asks for the step on; those who already strongly approve
# of primary school rate the two alike; employers lose two years of workers. The farms lose them too, so Agrarian
# gets a list of its own (after `modifications`). The mod's own ideologies carry the line in extra_ideologies.txt.
CHILDRENS_RIGHTS_STANCES = {
    **{k: "++" for k in (
        "ideology_reformer", "ideology_humanitarian", "ideology_humanitarian_royalist", "ideology_labor_movement",
        "ideology_modernizer", "ideology_modernizer_movement_2", "ideology_regenerator", "ideology_egalitarian",
        "ideology_egalitarian_modern", "ideology_materialist", "ideology_utilitarian_millian",
        "ideology_utilitarian_leader", "ideology_utilitarian_movement",
    )},
    "ideology_oriental_orthodox_patriarch": "+",
    "ideology_laissez_faire": "-",
    "ideology_interventionist": "-",
    "ideology_market_liberal": "--",
}

# --- lawgroup_migration (common/laws/02_migration.txt) ---
# The mod's four laws, for the vanilla ideologies that have a view on migration: the base game's three laws keep vanilla's
# stances, but for the nationalists' on Migration Controls (below). The mod's own ideologies carry the same four lines by hand in extra_ideologies.txt.
# Border Inspection sits between vanilla's stances on No Migration Controls and Migration Controls, National Quotas
# between Migration Controls and Closed Borders; those who judge people one by one oppose choosing them by nation.
# Nationalists oppose both kinds of foreigner, guest workers most; employers want the hands; humanitarians object to
# workers brought in without their families; those who want learning from abroad back selection.
def migration_constructor(guest, selective, inspection, quotas):
    """The stance codes on the mod's four migration laws, as (law, stance) pairs."""
    return list(zip(("law_guest_workers", "law_selective_immigration", "law_border_inspection", "law_national_quotas"),
                    (_STANCE_CODES[code] for code in (guest, selective, inspection, quotas))))


MIGRATION_STANCES = {
    "ideology_individualist": migration_constructor("+", "0", "0", "-"),
    "ideology_isolationist": migration_constructor("-", "0", "0", "+"),
    "ideology_populist": migration_constructor("-", "0", "0", "+"),
    "ideology_internationalist": migration_constructor("0", "+", "+", "-"),
    "ideology_reactionary": migration_constructor("-", "0", "0", "++"),
    "ideology_defensist": migration_constructor("-", "0", "0", "+"),
    "ideology_sovereignist": migration_constructor("-", "0", "0", "++"),
    "ideology_malthusian": migration_constructor("+", "0", "0", "-"),
    "ideology_rangaku": migration_constructor("0", "+", "+", "0"),
    "ideology_universalist": migration_constructor("0", "+", "0", "--"),
    "ideology_universalist_modern": migration_constructor("0", "+", "0", "--"),
    "ideology_humanitarian": migration_constructor("-", "0", "0", "--"),
    "ideology_sovereignist_leader": migration_constructor("-", "0", "0", "++"),
    "ideology_mitogaku": migration_constructor("-", "-", "-", "0"),
    "ideology_sovereignist_movement": migration_constructor("-", "0", "0", "++"),
    "ideology_reactionary_movement": migration_constructor("-", "0", "0", "++"),
    # One people: any foreigner is one too many, a trained one less so.
    **{k: migration_constructor("--", "-", "0", "++") for k in (
        "ideology_ethno_nationalist", "ideology_ethno_nationalist_movement",
    )},
    # Expel the barbarians: whoever opens the ports at all is wrong.
    **{k: migration_constructor("--", "-", "--", "-") for k in (
        "ideology_shojoi", "ideology_meiji_restorationist_movement_shojoi",
    )},
}
# Vanilla has these strongly approve of Migration Controls, its only step short of closing the border. Rated level with
# National Quotas it left nobody to ask for quotas, and no AI country had them by 1900 (owner, 2026-12-22): approve.
for _ideology in ("ideology_reactionary", "ideology_reactionary_movement", "ideology_ethno_nationalist",
                  "ideology_ethno_nationalist_movement", "ideology_sovereignist", "ideology_sovereignist_leader",
                  "ideology_sovereignist_movement"):
    MIGRATION_STANCES[_ideology].append(("law_migration_controls", "approve"))
# Vanilla gives these no view on migration, so the block names all seven laws.
_MIGRATION_NEUTRAL = [(law, "neutral") for law in (
    "law_no_migration_controls", "law_migration_controls", "law_closed_borders")]
MIGRATION_STANCES.update({
    "ideology_proletarian": _MIGRATION_NEUTRAL + migration_constructor("-", "0", "0", "0"),  # hired to undercut the union wage
    "ideology_plutocratic": _MIGRATION_NEUTRAL + migration_constructor("+", "+", "+", "-"),  # hands, and some order at the port
    "ideology_technocratic": _MIGRATION_NEUTRAL + migration_constructor("0", "+", "0", "0"),
})

# --- lawgroup_citizenship (common/laws/te_citizenship_laws.txt, #627) ---
# Confessional Citizenship, for the vanilla ideologies. Those with a view on citizenship add one line to it. The Devout's
# moralist ideologies and a few others had none: their block names every law, neutral on vanilla's. The law is meant to
# be rare (owner, 2026-12-23: "rare/fringe"): with the Devout and traditionalists for it, 220 of 272 countries held it
# in an AI-only game's 1866. Only those who would rule by the altar want it: theocrats, the throne-and-altar monarchists
# and the churches whose own clergy govern. The Devout otherwise disapprove, since it makes officials the judges of who
# belongs to the church, and so does the old order, whose standing rests on birth. A theocrat leading the Devout
# outweighs their own view. Someone must like it best of its group or no country will ever pass it (the migration
# laws' lesson, above).
_CITIZENSHIP_NEUTRAL = [(law, "neutral") for law in (
    "law_subjecthood", "law_ethnostate", "law_national_supremacy", "law_racial_segregation", "law_cultural_exclusion",
    "law_multicultural")]
_CONFESSIONAL = {
    "++": ("ideology_heavenly_kingdom_theocratic", "ideology_integralist", "ideology_integralist_movement",
           "ideology_carlist", "ideology_carlist_2", "ideology_carlist_movement", "ideology_carlist_movement_2",
           "ideology_miguelist", "ideology_miguelist_2", "ideology_miguelist_movement", "ideology_miguelist_movement_2"),
    # The movements of the old order have Subjecthood or Cultural Citizenship to ask for.
    "0": ("ideology_absolutist_movement", "ideology_conservative_praetorian", "ideology_tsarist_movement",
          "ideology_tsarist_constitutional_movement", "ideology_cossack_movement", "ideology_reactionary_movement",
          "ideology_enclavist", "ideology_anti_communist_movement",
          "ideology_austrian_hegemony", "ideology_pluralist_movement_1", "ideology_pluralist_movement_2",
          "ideology_pluralist_movement_3", "ideology_pluralist_movement_4"),
    # The Landowners, the Rural Folk and the Petite Bourgeoisie, then the rest.
    "-": ("ideology_hierarchic", "ideology_japan_hierarchic", "ideology_japan_hierarchic_2", "ideology_isolationist",
          "ideology_reactionary", "ideology_reformer", "ideology_jacksonian_democrat", "ideology_humanitarian_royalist",
          "ideology_sikh_militancy", "ideology_ilustrado", "ideology_ilustrado_leader",
          "ideology_national_liberal_movement",
          "ideology_liberal_praetorian", "ideology_sovereignist", "ideology_sovereignist_leader",
          "ideology_sovereignist_movement", "ideology_slave_revolt_movement", "ideology_fascist",
          "ideology_fascist_movement", "ideology_ethno_nationalist", "ideology_ethno_nationalist_movement"),
    "--": ("ideology_liberal", "ideology_liberal_modern", "ideology_liberal_movement",
           "ideology_liberal_republican_movement", "ideology_universalist", "ideology_universalist_modern",
           "ideology_internationalist", "ideology_humanitarian", "ideology_despotic_utopian", "ideology_anarchist",
           "ideology_anarchist_movement"),
}
_CONFESSIONAL_NEW_BLOCK = {
    "++": ("ideology_papal_moralist", "ideology_montenegrin_moralist", "ideology_ibadi_imamate", "ideology_theocrat"),
    "0": ("ideology_traditionalist_movement",),
    # The Devout and traditionalist leaders. The employers' hands come in every faith, and so do the union's members.
    "-": ("ideology_moralist", "ideology_buddhist_moralist", "ideology_hindu_moralist", "ideology_shinto_moralist",
          "ideology_traditionalist", "ideology_plutocratic", "ideology_egalitarian", "ideology_egalitarian_modern"),
    "--": ("ideology_communist_leader", "ideology_vanguardist", "ideology_communist_movement",
           "ideology_revolutionary_socialist_movement"),
}
# Service and Proprietary Citizenship, as (service, proprietary), for the same ideologies. The army and the peoples who held
# land for service want the first, and employers and landlords the second; those who live by wages like the second least.
# The Armed Forces' own ideology, Militarist, gets its block at the end of this file.
_SERVICE_PROPRIETARY = {
    ("++", "0"): ("ideology_conservative_praetorian",),
    ("++", "-"): ("ideology_liberal_praetorian", "ideology_cossack_movement", "ideology_sikh_militancy"),
    ("+", "0"): ("ideology_reactionary", "ideology_reactionary_movement", "ideology_austrian_hegemony"),
    ("+", "-"): ("ideology_fascist", "ideology_fascist_movement", "ideology_ethno_nationalist",
                 "ideology_ethno_nationalist_movement"),
    ("+", "--"): ("ideology_jacksonian_democrat", "ideology_heavenly_kingdom_theocratic",
                  "ideology_slave_revolt_movement"),
    ("0", "+"): ("ideology_anti_communist_movement",),
    ("0", "0"): ("ideology_absolutist_movement", "ideology_tsarist_movement", "ideology_tsarist_constitutional_movement",
                 "ideology_enclavist", "ideology_traditionalist", "ideology_traditionalist_movement"),
    # The church judges by faith, and so do the throne-and-altar monarchists.
    ("0", "-"): ("ideology_moralist", "ideology_buddhist_moralist", "ideology_hindu_moralist",
                 "ideology_shinto_moralist", "ideology_papal_moralist", "ideology_montenegrin_moralist",
                 "ideology_ibadi_imamate", "ideology_theocrat", "ideology_integralist", "ideology_integralist_movement",
                 "ideology_carlist", "ideology_carlist_2", "ideology_carlist_movement", "ideology_carlist_movement_2",
                 "ideology_miguelist", "ideology_miguelist_2", "ideology_miguelist_movement",
                 "ideology_miguelist_movement_2", "ideology_isolationist", "ideology_sovereignist",
                 "ideology_sovereignist_leader", "ideology_sovereignist_movement", "ideology_pluralist_movement_1",
                 "ideology_pluralist_movement_2", "ideology_pluralist_movement_3"),
    ("0", "--"): ("ideology_egalitarian", "ideology_egalitarian_modern", "ideology_communist_leader",
                  "ideology_vanguardist", "ideology_communist_movement", "ideology_revolutionary_socialist_movement"),
    ("-", "+"): ("ideology_hierarchic", "ideology_japan_hierarchic", "ideology_japan_hierarchic_2",
                 "ideology_plutocratic"),
    ("-", "-"): ("ideology_reformer", "ideology_humanitarian_royalist", "ideology_ilustrado",
                 "ideology_ilustrado_leader", "ideology_national_liberal_movement", "ideology_liberal",
                 "ideology_liberal_modern", "ideology_liberal_movement", "ideology_liberal_republican_movement",
                 "ideology_pluralist_movement_4"),
    ("-", "--"): ("ideology_universalist", "ideology_universalist_modern", "ideology_internationalist",
                  "ideology_humanitarian", "ideology_despotic_utopian"),
    ("--", "--"): ("ideology_anarchist", "ideology_anarchist_movement"),
}
CITIZENSHIP_STANCES = {
    **{ideology: [("law_confessional_citizenship", _STANCE_CODES[code])]
       for code, names in _CONFESSIONAL.items() for ideology in names},
    **{ideology: _CITIZENSHIP_NEUTRAL + [("law_confessional_citizenship", _STANCE_CODES[code])]
       for code, names in _CONFESSIONAL_NEW_BLOCK.items() for ideology in names},
}
assert sorted(CITIZENSHIP_STANCES) == sorted(name for names in _SERVICE_PROPRIETARY.values() for name in names)
for (_service, _proprietary), _names in _SERVICE_PROPRIETARY.items():
    for _ideology in _names:
        CITIZENSHIP_STANCES[_ideology] += [("law_service_citizenship", _STANCE_CODES[_service]),
                                           ("law_proprietary_citizenship", _STANCE_CODES[_proprietary])]

# --- lawgroup_labour_associations (common/laws/te_labor_association_laws.txt) ---
# The mod's one law, Sectoral Bargaining, for every vanilla ideology with a view on the group; the base game's six laws
# keep vanilla's stances. It is the reformist unions' goal, so whoever backs unions within the existing order rates it
# above Right to Associate: rated level, nobody would ask for it (National Quotas, 2026-12-22). Revolutionaries see a
# settlement that keeps the owners, corporatists unions free of the state, and the old order and employers a union with a
# seat at every table. No ideology in extra_ideologies.txt has a view on the group.
LABOR_ASSOCIATION_STANCES = {
    **{k: "++" for k in (
        "ideology_populist", "ideology_labor_movement", "ideology_reformer", "ideology_state_socialist",
        "ideology_state_socialist_movement",
    )},
    # Socialists of every kind, some of whom want more; and those the machine put out of work.
    **{k: "+" for k in ("ideology_socialist_movement", "ideology_luddite")},
    **{k: "0" for k in (
        "ideology_radical", "ideology_radical_movement", "ideology_bonapartist", "ideology_bonapartist_movement",
        "ideology_modernizer_leader", "ideology_modernizer_movement_1", "ideology_national_liberal_movement",
        "ideology_anti_communist_movement", "ideology_defensist",
    )},
    **{k: "-" for k in (
        "ideology_communist", "ideology_communist_leader", "ideology_communist_movement", "ideology_vanguardist",
        "ideology_revolutionary_socialist_movement", "ideology_anarchist", "ideology_anarchist_movement",
        "ideology_corporatist", "ideology_corporatist_leader", "ideology_corporatist_movement", "ideology_fascist",
        "ideology_integralist", "ideology_integralist_movement", "ideology_traditionalist",
        "ideology_traditionalist_minoritarian", "ideology_reactionary", "ideology_legitimist",
        "ideology_legitimist_movement", "ideology_orleanist", "ideology_orleanist_movement",
        "ideology_tokugawa_loyalist_movement", "ideology_tokugawa_loyalist_movement_2",
    )},
    **{k: "--" for k in ("ideology_individualist", "ideology_market_liberal")},
}

# --- lawgroup_frontier_ai_control (era 13 spec § 7.1; common/laws/te_frontier_ai_laws.txt) ---
# Who builds the most capable AI. Every list names all six laws, in file order
# (the ideology_lawgroup audit; test_frontier_ai_control.py). The placeholder
# held before AI Agents is neutral everywhere: nothing else can be enacted
# while it is held, and the group leaves it once AI Agents arrives. The spec's
# backers: the Armed Forces' ideologies peak at State Monopoly, the
# Industrialists' at Private Labs and the Intelligentsia's at Open Weights;
# most others meet at National Licensing. Applied to the vanilla ideologies
# in FRONTIER_AI_STANCES by the loop after `modifications`; the mod's own
# ideologies carry the same lists by hand in extra_ideologies.txt.
_FRONTIER_AI_LAWS = (
    "law_no_frontier_ai_policy",
    "law_private_ai_labs",
    "law_national_ai_licensing",
    "law_state_ai_monopoly",
    "law_international_ai_oversight",
    "law_open_weights",
)


def frontier_ai_constructor(*codes):
    """Five stance codes, Private Labs to Open Weights, as (law, stance) pairs
    after the neutral placeholder."""
    assert len(codes) == len(_FRONTIER_AI_LAWS) - 1
    return [(_FRONTIER_AI_LAWS[0], "neutral")] + [
        (law, _STANCE_CODES[code]) for law, code in zip(_FRONTIER_AI_LAWS[1:], codes)
    ]


FRONTIER_AI_LISTS = {
    #                                          Priv  Lic   State Intl  Open
    # The frontier as a weapon, kept at home.
    "military": frontier_ai_constructor("0", "+", "++", "--", "--"),
    # No laboratory answers to anyone but the state.
    "statist": frontier_ai_constructor("-", "+", "++", "-", "--"),
    # Control at home, and no foreign inspectors.
    "national": frontier_ai_constructor("0", "+", "+", "--", "-"),
    # A proprietary model is the moat.
    "market": frontier_ai_constructor("++", "-", "--", "-", "-"),
    # Build what you like, and publish it if you like.
    "libertarian": frontier_ai_constructor("+", "-", "--", "-", "+"),
    # Open science, held to account.
    "liberal": frontier_ai_constructor("0", "+", "--", "+", "++"),
    # A danger to everyone is everyone's business.
    "internationalist": frontier_ai_constructor("-", "+", "-", "++", "+"),
    # Not the bosses' machines: public control and shared gains.
    "labour": frontier_ai_constructor("--", "+", "+", "+", "+"),
    "vanguard": frontier_ai_constructor("--", "0", "++", "-", "0"),
    "totalitarian": frontier_ai_constructor("-", "0", "++", "--", "--"),
    # Whoever builds a mind answers for it.
    "religious": frontier_ai_constructor("-", "++", "0", "0", "--"),
    "traditional": frontier_ai_constructor("0", "+", "+", "-", "--"),
    "populist": frontier_ai_constructor("-", "+", "0", "-", "0"),
    "technocratic": frontier_ai_constructor("+", "++", "0", "+", "0"),
    "anarchist": frontier_ai_constructor("-", "--", "--", "-", "++"),
    # Faster, and in everyone's hands.
    "accelerationist": frontier_ai_constructor("+", "-", "-", "--", "++"),
}

FRONTIER_AI_STANCES = {
    **{k: "military" for k in ("ideology_jingoist", "ideology_jingoist_leader")},
    **{k: "statist" for k in (
        "ideology_loyalist", "ideology_authoritarian", "ideology_military_absolutist",
        "ideology_caudillismo", "ideology_corporatist_movement",
    )},
    **{k: "national" for k in (
        "ideology_patriotic", "ideology_reactionary", "ideology_isolationist", "ideology_ethno_nationalist",
        "ideology_reactionary_movement", "ideology_ethno_nationalist_movement",
    )},
    **{k: "market" for k in ("ideology_plutocratic", "ideology_laissez_faire", "ideology_market_liberal")},
    "ideology_individualist": "libertarian",
    **{k: "liberal" for k in (
        "ideology_liberal", "ideology_liberal_modern", "ideology_liberal_leader", "ideology_republican",
        "ideology_republican_leader", "ideology_constitutionalist", "ideology_anti_clerical",
        "ideology_radical", "ideology_liberal_movement", "ideology_radical_movement",
    )},
    **{k: "internationalist" for k in ("ideology_humanitarian", "ideology_pacifist")},
    **{k: "labour" for k in (
        "ideology_proletarian", "ideology_egalitarian", "ideology_egalitarian_modern", "ideology_communist",
        "ideology_state_socialist", "ideology_labor_movement", "ideology_socialist_movement",
    )},
    **{k: "vanguard" for k in (
        "ideology_communist_leader", "ideology_vanguardist", "ideology_communist_movement",
        "ideology_revolutionary_socialist_movement",
    )},
    **{k: "totalitarian" for k in ("ideology_fascist", "ideology_fascist_movement")},
    **{k: "religious" for k in (
        "ideology_pious", "ideology_moralist", "ideology_theocrat", "ideology_traditionalist_movement",
        "ideology_buddhist_moralist", "ideology_hindu_moralist", "ideology_hindu_moralist_british_india",
        "ideology_sikh_moralist", "ideology_shinto_moralist", "ideology_papal_moralist",
        "ideology_montenegrin_moralist", "ideology_orthodox_patriarch",
        "ideology_oriental_orthodox_patriarch", "ideology_russian_patriarch",
    )},
    **{k: "traditional" for k in (
        "ideology_paternalistic", "ideology_hierarchic", "ideology_patriarchal",
        "ideology_junker_paternalistic", "ideology_scholar_paternalistic", "ideology_papal_paternalistic",
        "ideology_republican_paternalistic", "ideology_japan_paternalistic", "ideology_japan_hierarchic",
    )},
    **{k: "populist" for k in (
        "ideology_populist", "ideology_agrarian", "ideology_particularist", "ideology_jacksonian_democrat",
        "ideology_agrarian_jeffersonian",
    )},
    **{k: "technocratic" for k in (
        "ideology_technocratic", "ideology_positivist", "ideology_meritocratic", "ideology_positivist_movement",
    )},
    **{k: "anarchist" for k in ("ideology_anarchist", "ideology_anarchist_movement")},
}


modifications = {
    "ideology_paternalistic": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_army_model": pmc_disapprove + [
            ("law_peasant_levies", "approve"),
            ("law_national_militia", "neutral"),
            ("law_professional_army", "neutral"),
            ("law_mass_conscription", "disapprove"),
            ("law_revolutionary_guard", "strongly_disapprove"),
        ],
        "lawgroup_navy_model": navy_imperialist + [
            ("law_merchant_navy", "neutral"),
            ("law_jeune_ecole", "neutral"),
            ("law_professional_navy", "approve"),
            ("law_diplomatic_navy", "approve"),
        ],
        "lawgroup_privacy_rights": anti_privacy_entry,
        "lawgroup_human_augmentation": highly_regulated_augmentation,
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "++"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "+"
        ),
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_state_power": [
            ("law_feudal_contracts", "strongly_approve"),
            ("law_unitary_state", "approve"),
            ("law_federal_system", "neutral"),
            ("law_devolution", "disapprove"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "approve"),
            ("law_donation_limits", "disapprove"),
            ("law_publicly_funded_elections", "strongly_disapprove"),
        ],
        "lawgroup_financial_regulation": finreg_paternalistic,
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "strongly_approve"),
            ("law_ban_on_genetic_modification", "approve"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "disapprove"),
            ("law_state_eugenics_program", "strongly_disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "approve"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_language_policy": language_traditionalist,
        "lawgroup_antitrust": antitrust_dirigiste,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove,
    },
    "ideology_particularist": {
        "lawgroup_navy_model": navy_defensive + [
            ("law_merchant_navy", "neutral"),
            ("law_jeune_ecole", "approve"),
            ("law_professional_navy", "disapprove"),
            ("law_diplomatic_navy", "disapprove"),
        ],
        "lawgroup_privacy_rights": pro_privacy_entry,
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_national_bank": ministry_constructor("national_bank", "--"),
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "-"
        ),
        "lawgroup_ministry_of_urban_planning": ministry_constructor(
            "ministry_of_urban_planning", "--"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "-"
        ),
        "lawgroup_state_power": [
            ("law_feudal_contracts", "approve"),
            ("law_unitary_state", "strongly_disapprove"),
            ("law_federal_system", "approve"),
            ("law_devolution", "strongly_approve"),
        ],
        "lawgroup_financial_regulation": finreg_populist,
        "lawgroup_language_policy": language_pluralist,
        "lawgroup_antitrust": antitrust_traditional,
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_patriotic": {
        # Section 13 puts the Petite Bourgeoisie on the hard-money side, and
        # ideology_reactionary alone does not get them there:
        # ideology_meritocratic already carries advanced_curency, so the two
        # cancel to roughly nothing. This is the third PB baseline and the only
        # one still free. Its other holder is the Armed Forces, for whom it is
        # the right answer rather than a side effect — an officer corps on fixed
        # salaries and fixed pensions is the classic sound-money constituency,
        # which is also why section 13's own "Inflation >= 8%" row already puts
        # ig_armed_forces on the losing side of it. Fiat is neutral rather than
        # opposed (sound_money_currency, above).
        "lawgroup_monetary_policy": sound_money_currency,
        "lawgroup_army_model": pmc_disapprove + [
            ("law_peasant_levies", "disapprove"),
            ("law_national_militia", "neutral"),
            ("law_professional_army", "approve"),
            ("law_mass_conscription", "approve"),
            ("law_revolutionary_guard", "disapprove"),
        ],
        "lawgroup_navy_model": navy_imperialist,
        "lawgroup_privacy_rights": anti_privacy_entry,
        "lawgroup_rules_of_war": aggressive_rules_of_war,
        "lawgroup_ministry_of_foreign_affairs": ministry_constructor(
            "ministry_of_foreign_affairs", "+"
        ),
        "lawgroup_ministry_of_war": ministry_constructor("ministry_of_war", "++"),
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "++"
        ),
        "lawgroup_ministry_of_culture": ministry_constructor(
            "ministry_of_culture", "+"
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "--"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "--"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "+"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "+"
        ),
        "lawgroup_state_power": [
            ("law_feudal_contracts", "disapprove"),
            ("law_unitary_state", "strongly_approve"),
            ("law_federal_system", "neutral"),
            ("law_devolution", "disapprove"),
        ],
        "lawgroup_language_policy": language_assimilationist,
        "lawgroup_antitrust": antitrust_corporatist_nat,
        "lawgroup_policing": private_policing_disapprove,
    },
    "ideology_liberal": {
        "lawgroup_monetary_policy": advanced_curency,
        "lawgroup_privacy_rights": pro_privacy_entry,
        "lawgroup_right_to_information": anti_secrecy,
        "lawgroup_human_augmentation": lightly_regulated_augmentation,
        "lawgroup_LGBTQ_rights": lgbtq_like,
        "lawgroup_rules_of_war": liberal_rules_of_war,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_rights_of_women": [("law_protected_class", "disapprove")],
        "lawgroup_ministry_of_foreign_affairs": ministry_constructor(
            "ministry_of_foreign_affairs", "+"
        ),
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "-"
        ),
        "lawgroup_ministry_of_culture": ministry_constructor(
            "ministry_of_culture", "+"
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "+"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "-"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "--"
        ),
        "lawgroup_inheritance": moderate_inheritance,
        "lawgroup_minority_rights": minority_like,
        "lawgroup_state_power": [
            ("law_feudal_contracts", "strongly_disapprove"),
            ("law_unitary_state", "disapprove"),
            ("law_federal_system", "approve"),
            ("law_devolution", "neutral"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "disapprove"),
            ("law_donation_limits", "approve"),
            ("law_publicly_funded_elections", "approve"),
        ],
        "lawgroup_financial_regulation": finreg_liberal,
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "strongly_approve"),
            ("law_state_controlled_internet", "strongly_disapprove"),
            ("law_net_neutrality", "approve"),
        ],
        "lawgroup_language_policy": language_pluralist,
        "lawgroup_antitrust": antitrust_ordoliberal,
        "lawgroup_policing": [
            ("law_private_policing", "neutral"),
        ],
    },
    "ideology_liberal_modern": {
        "lawgroup_monetary_policy": advanced_curency,
        "lawgroup_privacy_rights": pro_privacy_entry,
        "lawgroup_human_augmentation": lightly_regulated_augmentation,
        "lawgroup_LGBTQ_rights": lgbtq_like,
        "lawgroup_rules_of_war": liberal_rules_of_war,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_rights_of_women": [("law_protected_class", "disapprove")],
        "lawgroup_ministry_of_foreign_affairs": ministry_constructor(
            "ministry_of_foreign_affairs", "+"
        ),
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "-"
        ),
        "lawgroup_ministry_of_culture": ministry_constructor(
            "ministry_of_culture", "+"
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "+"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "-"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "--"
        ),
        "lawgroup_ministry_of_urban_planning": ministry_constructor(
            "ministry_of_urban_planning", "+"
        ),
        "lawgroup_ministry_of_consumer_protection": ministry_constructor(
            "ministry_of_consumer_protection", "+"
        ),
        "lawgroup_minority_rights": minority_like,
        "lawgroup_state_power": [
            ("law_feudal_contracts", "strongly_disapprove"),
            ("law_unitary_state", "disapprove"),
            ("law_federal_system", "approve"),
            ("law_devolution", "approve"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "disapprove"),
            ("law_donation_limits", "approve"),
            ("law_publicly_funded_elections", "approve"),
        ],
        "lawgroup_financial_regulation": finreg_liberal,
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "strongly_approve"),
            ("law_state_controlled_internet", "strongly_disapprove"),
            ("law_net_neutrality", "approve"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "disapprove"),
            ("law_pro_natalist_subsidies", "disapprove"),
            ("law_state_sponsored_family_planning", "strongly_approve"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "disapprove"),
            ("law_ban_on_genetic_modification", "neutral"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "strongly_approve"),
            ("law_state_eugenics_program", "strongly_disapprove"),
        ],
        "lawgroup_language_policy": language_technologist,
        "lawgroup_antitrust": antitrust_ordoliberal,
        "lawgroup_policing": [
            ("law_private_policing", "neutral"),
        ],
    },
    "ideology_market_liberal": {
        "lawgroup_army_model": pmc_approve + [
            ("law_peasant_levies", "disapprove"),
            ("law_national_militia", "neutral"),
            ("law_professional_army", "approve"),
            ("law_mass_conscription", "disapprove"),
            ("law_revolutionary_guard", "strongly_disapprove"),
        ],
        "lawgroup_navy_model": navy_imperialist,
        "lawgroup_privacy_rights": reform_privacy_entry,
        "lawgroup_human_augmentation": lightly_regulated_augmentation,
        "lawgroup_intellectual_property": moderate_ip_laws,
        "lawgroup_LGBTQ_rights": lgbtq_indifference,
        "lawgroup_rules_of_war": liberal_rules_of_war,
        "lawgroup_criminal_justice": moderate_criminal_justice,
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "-"
        ),
        "lawgroup_national_bank": ministry_constructor("national_bank", "+"),
        "lawgroup_ministry_of_the_environment": ministry_constructor(
            "ministry_of_the_environment", "-"
        ),
        "lawgroup_resource_transition": transition_constructor("-"),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "-"
        ),
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "-"
        ),
        "lawgroup_ministry_of_consumer_protection": ministry_constructor(
            "ministry_of_consumer_protection", "--"
        ),
        "lawgroup_ministry_of_urban_planning": ministry_constructor(
            "ministry_of_urban_planning", "-"
        ),
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "-"
        ),
        "lawgroup_minority_rights": minority_like,
        "lawgroup_financial_regulation": finreg_market_liberal,
        "lawgroup_language_policy": language_assimilationist,
        "lawgroup_antitrust": antitrust_laissez_faire,
        "lawgroup_bureaucracy": [
            ("law_contracted_administration", "approve"),
            ("law_appointed_bureaucrats", "neutral"),
            ("law_elected_bureaucrats", "approve"),
            ("law_hereditary_bureaucrats", "disapprove"),
            ("law_automated_bureaucracy", "neutral"),
            ("law_communal_administration", "disapprove"),
            ("law_military_bureaucrats", "disapprove"),
        ],
    },
    "ideology_traditionalist": {
        "lawgroup_army_model": pmc_disapprove + [
            ("law_peasant_levies", "approve"),
            ("law_national_militia", "neutral"),
            ("law_professional_army", "neutral"),
            ("law_mass_conscription", "disapprove"),
            ("law_revolutionary_guard", "strongly_disapprove"),
        ],
        "lawgroup_privacy_rights": trad_privacy_entry,
        "lawgroup_human_augmentation": anti_augmentation,
        "lawgroup_intellectual_property": moderate_ip_laws,
        "lawgroup_LGBTQ_rights": lgbtq_dislike,
        "lawgroup_rules_of_war": traditional_rules_of_war,
        "lawgroup_criminal_justice": regressive_criminal_justice,
        "lawgroup_rights_of_women": [("law_protected_class", "strongly_disapprove")],
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "-"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "+"
        ),
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "+"
        ),
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_minority_rights": minority_dislike,
        "lawgroup_language_policy": language_traditionalist,
        "lawgroup_antitrust": antitrust_traditional,
    },
    "ideology_reformer": {
        "lawgroup_privacy_rights": reform_privacy_entry,
        "lawgroup_human_augmentation": medical_augmentation,
        "lawgroup_intellectual_property": moderate_ip_laws,
        "lawgroup_LGBTQ_rights": lgbtq_like,
        "lawgroup_rules_of_war": moderate_rules_of_war,
        "lawgroup_criminal_justice": moderate_criminal_justice,
        "lawgroup_rights_of_women": [("law_protected_class", "disapprove")],
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_ministry_of_urban_planning": ministry_constructor(
            "ministry_of_urban_planning", "+"
        ),
        "lawgroup_inheritance": reform_inheritance,
        "lawgroup_minority_rights": minority_like,
        "lawgroup_language_policy": language_reformist,
        "lawgroup_antitrust": antitrust_ordoliberal,
    },
    "ideology_populist": {
        "lawgroup_monetary_policy": cross_of_gold_currency,
        "lawgroup_army_model": pmc_disapprove,
        "lawgroup_privacy_rights": reform_privacy_entry,
        "lawgroup_right_to_information": anti_secrecy,
        "lawgroup_human_augmentation": populist_augmentation,
        "lawgroup_ministry_of_culture": ministry_constructor(
            "ministry_of_culture", "+"
        ),
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["+", "-"]
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "+"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "-"
        ),
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_approve"),
        ],
        "lawgroup_minority_rights": minority_like,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
    },
    "ideology_radical": {
        "lawgroup_privacy_rights": pro_privacy_entry,
        "lawgroup_LGBTQ_rights": lgbtq_love,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "-"
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "+"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "--"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "--"
        ),
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_approve"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_approve"),
        ],
        "lawgroup_language_policy": language_pluralist,
        "lawgroup_antitrust": antitrust_ordoliberal,
        "lawgroup_bureaucracy": [
            ("law_communal_administration", "approve"),
            ("law_appointed_bureaucrats", "disapprove"),
            ("law_elected_bureaucrats", "strongly_approve"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "disapprove"),
            ("law_military_bureaucrats", "disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "neutral"),
            ("law_local_police", "disapprove"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "strongly_disapprove"),
        ],
    },
    "ideology_state_socialist": {
        "lawgroup_army_model": pmc_disapprove + [
            ("law_peasant_levies", "disapprove"),
            ("law_national_militia", "approve"),
            ("law_professional_army", "neutral"),
            ("law_mass_conscription", "neutral"),
            ("law_revolutionary_guard", "neutral"),
        ],
        "lawgroup_navy_model": navy_defensive + [
            ("law_merchant_navy", "approve"),
            ("law_jeune_ecole", "neutral"),
            ("law_professional_navy", "disapprove"),
            ("law_diplomatic_navy", "neutral"),
        ],
        "lawgroup_privacy_rights": reform_privacy_entry,
        "lawgroup_human_augmentation": medical_augmentation,
        "lawgroup_intellectual_property": loose_ip_laws,
        "lawgroup_LGBTQ_rights": lgbtq_like,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "-"
        ),
        "lawgroup_ministry_of_the_environment": ministry_constructor(
            "ministry_of_the_environment", "+"
        ),
        "lawgroup_resource_transition": transition_constructor("+"),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "+"
        ),
        "lawgroup_welfare": [
            ("law_no_social_security", "strongly_disapprove"),
            ("law_poor_laws", "disapprove"),
            ("law_wage_subsidies", "neutral"),
            ("law_old_age_pension", "approve"),
            ("law_universal_basic_income", "approve"),
            ("law_post-scarcity", "strongly_approve"),
        ],
        "lawgroup_ministry_of_consumer_protection": ministry_constructor(
            "ministry_of_consumer_protection", "++"
        ),
        "lawgroup_ministry_of_urban_planning": ministry_constructor(
            "ministry_of_urban_planning", "+"
        ),
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "--"
        ),
        "lawgroup_inheritance": reform_inheritance,
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_financial_regulation": finreg_social_dem,
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "disapprove"),
            ("law_pro_natalist_subsidies", "disapprove"),
            ("law_state_sponsored_family_planning", "strongly_approve"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "disapprove"),
        ],
        "lawgroup_language_policy": language_pluralist,
        "lawgroup_antitrust": antitrust_ordoliberal,
        "lawgroup_bureaucracy": [
            ("law_contracted_administration", "disapprove"),
            ("law_appointed_bureaucrats", "approve"),
            ("law_elected_bureaucrats", "approve"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_automated_bureaucracy", "neutral"),
            ("law_communal_administration", "neutral"),
            ("law_military_bureaucrats", "disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "disapprove"),
            ("law_local_police", "neutral"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "disapprove"),
        ],
    },
    "ideology_vanguardist": {
        "lawgroup_army_model": pmc_strongly_disapprove + [
            ("law_peasant_levies", "strongly_disapprove"),
            ("law_national_militia", "neutral"),
            ("law_professional_army", "neutral"),
            ("law_mass_conscription", "strongly_approve"),
            ("law_revolutionary_guard", "approve"),
        ],
        "lawgroup_navy_model": navy_defensive + [
            ("law_merchant_navy", "neutral"),
            ("law_jeune_ecole", "approve"),
            ("law_professional_navy", "neutral"),
            ("law_diplomatic_navy", "disapprove"),
        ],
        "lawgroup_privacy_rights": extremist_privacy_entry,
        "lawgroup_intellectual_property": communal_ip_laws,
        "lawgroup_rules_of_war": aggressive_rules_of_war,
        "lawgroup_criminal_justice": regressive_criminal_justice,
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "+"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "+"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "++"
        ),
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "-"
        ),
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "approve"),
            ("law_liquid_democracy", "disapprove"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "disapprove"),
            ("law_ban_on_genetic_modification", "disapprove"),
            ("law_corporate_genetic_licensing", "neutral"),
            ("law_open_source_genetics", "approve"),
            ("law_state_eugenics_program", "approve"),
        ],
        # Communal Child-Rearing belongs to those who would do without the family or the state: utopians, anarchists,
        # feminists and the communist movement. Ruling communists kept the family and paid for births (owner, 2026-12-31).
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_disapprove"),
            ("law_pro_natalist_subsidies", "approve"),
            ("law_state_sponsored_family_planning", "approve"),
            ("law_population_control_measures", "approve"),
            ("law_communal_child_rearing", "neutral"),
        ],
        "lawgroup_language_policy": language_reformist,
        "lawgroup_antitrust": antitrust_command_coop,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "approve"),
            ("law_contracted_administration", "disapprove"),
            ("law_communal_administration", "disapprove"),
            ("law_appointed_bureaucrats", "strongly_approve"),
            ("law_elected_bureaucrats", "disapprove"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_military_bureaucrats", "strongly_disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "strongly_disapprove"),
            ("law_local_police", "disapprove"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "approve"),
        ],
    },
    "ideology_fascist": {
        "lawgroup_army_model": pmc_strongly_disapprove,
        "lawgroup_navy_model": navy_jingoist + [
            ("law_merchant_navy", "disapprove"),
            ("law_jeune_ecole", "disapprove"),
            ("law_professional_navy", "strongly_approve"),
            ("law_diplomatic_navy", "approve"),
        ],
        "lawgroup_privacy_rights": extremist_privacy_entry,
        "lawgroup_human_augmentation": extremist_augmentation,
        "lawgroup_LGBTQ_rights": lgbtq_hate,
        "lawgroup_rules_of_war": aggressive_rules_of_war,
        "lawgroup_right_to_information": pro_secrecy,
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "++"
        ),
        "lawgroup_ministry_of_the_environment": ministry_constructor(
            "ministry_of_the_environment", "-"
        ),
        "lawgroup_resource_transition": transition_constructor("-"),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "--"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "++"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "++"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "-"
        ),
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
        "lawgroup_minority_rights": minority_hate,
        "lawgroup_state_power": [
            ("law_feudal_contracts", "strongly_disapprove"),
            ("law_unitary_state", "strongly_approve"),
            ("law_federal_system", "disapprove"),
            ("law_devolution", "strongly_disapprove"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "approve"),
            ("law_donation_limits", "neutral"),
            ("law_publicly_funded_elections", "disapprove"),
        ],
        "lawgroup_financial_regulation": finreg_fascist,
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "disapprove"),
            ("law_state_controlled_internet", "strongly_approve"),
            ("law_net_neutrality", "neutral"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "disapprove"),
            ("law_ban_on_genetic_modification", "neutral"),
            ("law_corporate_genetic_licensing", "neutral"),
            ("law_open_source_genetics", "disapprove"),
            ("law_state_eugenics_program", "strongly_approve"),
        ],
        "lawgroup_language_policy": language_ethno_nationalist,
        "lawgroup_antitrust": antitrust_corporatist_nat,
        "lawgroup_criminal_justice": fascist_criminal_justice,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "strongly_disapprove"),
            ("law_local_police", "disapprove"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "strongly_approve"),
        ],
    },
    "ideology_anarchist": {
        "lawgroup_army_model": pmc_strongly_disapprove + [
            ("law_peasant_levies", "strongly_disapprove"),
            ("law_national_militia", "strongly_approve"),
            ("law_professional_army", "disapprove"),
            ("law_mass_conscription", "disapprove"),
            ("law_revolutionary_guard", "approve"),
        ],
        "lawgroup_navy_model": navy_defensive + [
            ("law_merchant_navy", "neutral"),
            ("law_jeune_ecole", "neutral"),
            ("law_professional_navy", "disapprove"),
            ("law_diplomatic_navy", "disapprove"),
        ],
        "lawgroup_privacy_rights": pro_privacy_entry,
        "lawgroup_human_augmentation": unregulated_augmentation,
        "lawgroup_intellectual_property": communal_ip_laws,
        "lawgroup_LGBTQ_rights": lgbtq_love,
        "lawgroup_rules_of_war": pacifist_rules_of_war,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "--"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "--"
        ),
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "-"
        ),
        "lawgroup_inheritance": anarchist_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "strongly_approve"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_minority_rights": minority_like,
        "lawgroup_state_power": [
            ("law_feudal_contracts", "strongly_disapprove"),
            ("law_unitary_state", "strongly_disapprove"),
            ("law_federal_system", "disapprove"),
            ("law_devolution", "approve"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "disapprove"),
            ("law_donation_limits", "neutral"),
            ("law_publicly_funded_elections", "approve"),
        ],
        "lawgroup_financial_regulation": finreg_anarchist,
        "lawgroup_monetary_policy": libertarian_currency,
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "strongly_approve"),
            ("law_state_controlled_internet", "strongly_disapprove"),
            ("law_net_neutrality", "approve"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "neutral"),
            ("law_ban_on_genetic_modification", "neutral"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "approve"),
            ("law_state_eugenics_program", "strongly_disapprove"),
        ],
        "lawgroup_language_policy": language_technologist,
        "lawgroup_antitrust": antitrust_command_coop,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
            ("law_appointed_bureaucrats", "disapprove"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
        ],
        "lawgroup_policing": private_policing_strongly_disapprove,
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "disapprove"),
            ("law_pro_natalist_subsidies", "strongly_disapprove"),
            ("law_state_sponsored_family_planning", "approve"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "approve"),
        ],
    },
    "ideology_laissez_faire": {
        "lawgroup_army_model": pmc_strongly_approve + [
            ("law_peasant_levies", "disapprove"),
            ("law_national_militia", "neutral"),
            ("law_professional_army", "approve"),
            ("law_mass_conscription", "disapprove"),
            ("law_revolutionary_guard", "strongly_disapprove"),
        ],
        "lawgroup_navy_model": navy_imperialist,
        "lawgroup_ministry_of_commerce": ministry_constructor(
            "ministry_of_commerce", "++"
        ),
        "lawgroup_national_bank": ministry_constructor("national_bank", "+"),
        "lawgroup_ministry_of_the_environment": ministry_constructor(
            "ministry_of_the_environment", "--"
        ),
        "lawgroup_resource_transition": transition_constructor("--"),
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["--", "+"]
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "-"
        ),
        "lawgroup_ministry_of_urban_planning": ministry_constructor(
            "ministry_of_urban_planning", "-"
        ),
        "lawgroup_ministry_of_consumer_protection": ministry_constructor(
            "ministry_of_consumer_protection", "--"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "-"
        ),
        "lawgroup_state_power": [
            ("law_feudal_contracts", "strongly_disapprove"),
            ("law_unitary_state", "approve"),
            ("law_federal_system", "disapprove"),
            ("law_devolution", "neutral"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "strongly_approve"),
            ("law_donation_limits", "disapprove"),
            ("law_publicly_funded_elections", "strongly_disapprove"),
        ],
        "lawgroup_financial_regulation": finreg_laissez_faire,
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "approve"),
            ("law_state_controlled_internet", "disapprove"),
            ("law_net_neutrality", "disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "neutral"),
            ("law_pro_natalist_subsidies", "disapprove"),
            ("law_state_sponsored_family_planning", "neutral"),
            ("law_population_control_measures", "disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_contracted_administration", "approve"),
            ("law_appointed_bureaucrats", "neutral"),
            ("law_elected_bureaucrats", "neutral"),
            ("law_hereditary_bureaucrats", "disapprove"),
            ("law_automated_bureaucracy", "neutral"),
            ("law_communal_administration", "disapprove"),
            ("law_military_bureaucrats", "disapprove"),
        ],
    },
    "ideology_moralist": {
        "lawgroup_army_model": pmc_strongly_disapprove + [
            ("law_peasant_levies", "neutral"),
            ("law_national_militia", "neutral"),
            ("law_professional_army", "neutral"),
            ("law_mass_conscription", "neutral"),
            ("law_revolutionary_guard", "strongly_disapprove"),
        ],
        "lawgroup_human_augmentation": anti_augmentation,
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "-"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "+"
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "-"
        ),
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "disapprove"),
            ("law_state_controlled_internet", "approve"),
            ("law_net_neutrality", "neutral"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "neutral"),
            ("law_ban_on_genetic_modification", "strongly_approve"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "disapprove"),
            ("law_state_eugenics_program", "strongly_disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_approve"),
            ("law_pro_natalist_subsidies", "approve"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
    },
    "ideology_egalitarian": {
        "lawgroup_LGBTQ_rights": lgbtq_indifference,
        "lawgroup_criminal_justice": moderate_criminal_justice,
        "lawgroup_ministry_of_consumer_protection": ministry_constructor(
            "ministry_of_consumer_protection", "++"
        ),
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_language_policy": language_pluralist,
        "lawgroup_antitrust": antitrust_ordoliberal,
    },
    "ideology_egalitarian_modern": {
        "lawgroup_LGBTQ_rights": lgbtq_love,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_rights_of_women": [("law_protected_class", "approve")],
        "lawgroup_ministry_of_consumer_protection": ministry_constructor(
            "ministry_of_consumer_protection", "++"
        ),
        "lawgroup_language_policy": language_pluralist,
        "lawgroup_antitrust": antitrust_ordoliberal,
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "disapprove"),
            ("law_local_police", "neutral"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "strongly_disapprove"),
        ],
    },
    "ideology_meritocratic": {
        "lawgroup_human_augmentation": unregulated_augmentation,
        "lawgroup_intellectual_property": strict_ip_laws,
        "lawgroup_monetary_policy": advanced_curency,
        "lawgroup_ministry_of_war": ministry_constructor("ministry_of_war", "+"),
        "lawgroup_ministry_of_commerce": ministry_constructor(
            "ministry_of_commerce", "+"
        ),
        "lawgroup_national_bank": ministry_constructor("national_bank", "+"),
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["--", "-"]
        ),
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_ministry_of_consumer_protection": ministry_constructor(
            "ministry_of_consumer_protection", "-"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "-"
        ),
        "lawgroup_ministry_of_urban_planning": ministry_constructor(
            "ministry_of_urban_planning", "+"
        ),
        "lawgroup_inheritance": moderate_inheritance,
        "lawgroup_financial_regulation": finreg_meritocratic,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    "ideology_jingoist": {
        "lawgroup_army_model": pmc_disapprove,
        "lawgroup_navy_model": navy_jingoist + [
            ("law_merchant_navy", "disapprove"),
            ("law_jeune_ecole", "neutral"),
            ("law_professional_navy", "strongly_approve"),
            ("law_diplomatic_navy", "approve"),
        ],
        "lawgroup_human_augmentation": militarist_augmentation,
        "lawgroup_right_to_information": pro_secrecy,
        "lawgroup_ministry_of_foreign_affairs": ministry_constructor(
            "ministry_of_foreign_affairs", "+"
        ),
        "lawgroup_ministry_of_war": ministry_constructor("ministry_of_war", "++"),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "+"
        ),
        "lawgroup_colonization": [("law_neocolonialism", "neutral")],
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "disapprove"),
            ("law_state_controlled_internet", "strongly_approve"),
            ("law_net_neutrality", "disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "neutral"),
            ("law_pro_natalist_subsidies", "strongly_approve"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "neutral"),
            ("law_communal_child_rearing", "disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "disapprove"),
            ("law_local_police", "neutral"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "approve"),
        ],
    },
    "ideology_jingoist_leader": {
        "lawgroup_army_model": pmc_disapprove,
        "lawgroup_navy_model": navy_jingoist,
        "lawgroup_human_augmentation": militarist_augmentation,
        "lawgroup_ministry_of_foreign_affairs": ministry_constructor(
            "ministry_of_foreign_affairs", "++"
        ),
        "lawgroup_ministry_of_war": ministry_constructor("ministry_of_war", "++"),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "+"
        ),
        "lawgroup_rules_of_war": aggressive_rules_of_war,
        "lawgroup_colonization": [("law_neocolonialism", "neutral")],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "neutral"),
            ("law_ban_on_genetic_modification", "disapprove"),
            ("law_corporate_genetic_licensing", "neutral"),
            ("law_open_source_genetics", "disapprove"),
            ("law_state_eugenics_program", "strongly_approve"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "disapprove"),
            ("law_local_police", "neutral"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "approve"),
        ],
    },
    "ideology_individualist": {
        "lawgroup_army_model": pmc_approve + [
            ("law_peasant_levies", "disapprove"),
            ("law_national_militia", "neutral"),
            ("law_professional_army", "approve"),
            ("law_mass_conscription", "disapprove"),
            ("law_revolutionary_guard", "strongly_disapprove"),
        ],
        "lawgroup_human_augmentation": unregulated_augmentation,
        "lawgroup_welfare": [
            ("law_no_social_security", "neutral"),
            ("law_poor_laws", "approve"),
            ("law_wage_subsidies", "disapprove"),
            ("law_old_age_pension", "strongly_disapprove"),
            ("law_universal_basic_income", "strongly_disapprove"),
            ("law_post-scarcity", "disapprove"),
        ],
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_ministry_of_consumer_protection": ministry_constructor(
            "ministry_of_consumer_protection", "--"
        ),
        "lawgroup_inheritance": moderate_inheritance,
    },
    "ideology_proletarian": {
        "lawgroup_monetary_policy": cross_of_gold_currency,
        "lawgroup_army_model": pmc_strongly_disapprove + [
            ("law_peasant_levies", "disapprove"),
            ("law_national_militia", "approve"),
            ("law_professional_army", "neutral"),
            ("law_mass_conscription", "neutral"),
            ("law_revolutionary_guard", "approve"),
        ],
        "lawgroup_navy_model": navy_defensive + [
            ("law_merchant_navy", "neutral"),
            ("law_jeune_ecole", "approve"),
            ("law_professional_navy", "disapprove"),
            ("law_diplomatic_navy", "disapprove"),
        ],
        "lawgroup_intellectual_property": communal_ip_laws,
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["++", "--"]
        ),
        "lawgroup_welfare": [
            ("law_no_social_security", "strongly_disapprove"),
            ("law_poor_laws", "strongly_disapprove"),
            ("law_wage_subsidies", "disapprove"),
            ("law_old_age_pension", "neutral"),
            ("law_universal_basic_income", "approve"),
            ("law_post-scarcity", "strongly_approve"),
        ],
        "lawgroup_ministry_of_urban_planning": ministry_constructor(
            "ministry_of_urban_planning", "++"
        ),
        "lawgroup_inheritance": progressive_inheritance,
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "neutral"),
            ("law_state_controlled_internet", "neutral"),
            ("law_net_neutrality", "approve"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "neutral"),
            ("law_ban_on_genetic_modification", "neutral"),
            ("law_corporate_genetic_licensing", "strongly_disapprove"),
            ("law_open_source_genetics", "approve"),
            ("law_state_eugenics_program", "disapprove"),
        ],
        "lawgroup_financial_regulation": finreg_socialist,
        "lawgroup_bureaucracy": [
            ("law_contracted_administration", "disapprove"),
            ("law_communal_administration", "approve"),
            ("law_appointed_bureaucrats", "neutral"),
            ("law_elected_bureaucrats", "approve"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_automated_bureaucracy", "disapprove"),
            ("law_military_bureaucrats", "disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "neutral"),
            ("law_local_police", "neutral"),
            ("law_dedicated_police", "neutral"),
            ("law_militarized_police", "strongly_disapprove"),
        ],
    },
    "ideology_communist_leader": {
        "lawgroup_army_model": pmc_strongly_disapprove + [
            ("law_peasant_levies", "strongly_disapprove"),
        ],
        "lawgroup_navy_model": navy_defensive + [
            ("law_merchant_navy", "neutral"),
            ("law_jeune_ecole", "approve"),
            ("law_professional_navy", "disapprove"),
            ("law_diplomatic_navy", "disapprove"),
        ],
        "lawgroup_intellectual_property": communal_ip_laws,
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "+"
        ),
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["++", "--"]
        ),
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "-"
        ),
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "+"
        ),
        "lawgroup_inheritance": communist_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_disapprove"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "neutral"),
            ("law_population_control_measures", "disapprove"),
            ("law_communal_child_rearing", "neutral"),
        ],
        "lawgroup_financial_regulation": finreg_communist,
        "lawgroup_language_policy": language_reformist,
        "lawgroup_antitrust": antitrust_command_coop,
        "lawgroup_bureaucracy": [
            ("law_contracted_administration", "disapprove"),
            ("law_communal_administration", "approve"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_automated_bureaucracy", "neutral"),
        ],
        "lawgroup_policing": private_policing_strongly_disapprove + [
            ("law_no_police", "neutral"),
            ("law_local_police", "approve"),
            ("law_dedicated_police", "neutral"),
            ("law_militarized_police", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    "ideology_pacifist": {
        "lawgroup_army_model": pmc_disapprove,
        "lawgroup_navy_model": navy_pacifist,
        "lawgroup_ministry_of_war": ministry_constructor("ministry_of_war", "--"),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "++"
        ),
        "lawgroup_rules_of_war": pacifist_rules_of_war,
        "lawgroup_colonization": [("law_neocolonialism", "neutral")],
    },
    "ideology_plutocratic": {
        "lawgroup_army_model": pmc_strongly_approve + [
            ("law_peasant_levies", "disapprove"),
            ("law_national_militia", "disapprove"),
            ("law_professional_army", "approve"),
            ("law_mass_conscription", "disapprove"),
            ("law_revolutionary_guard", "strongly_disapprove"),
        ],
        "lawgroup_navy_model": navy_imperialist + [
            ("law_merchant_navy", "strongly_approve"),
            ("law_jeune_ecole", "neutral"),
            ("law_professional_navy", "neutral"),
            ("law_diplomatic_navy", "approve"),
        ],
        "lawgroup_intellectual_property": strict_ip_laws,
        "lawgroup_monetary_policy": advanced_curency,
        "lawgroup_ministry_of_culture": ministry_constructor(
            "ministry_of_culture", "-"
        ),
        "lawgroup_governance_principles": [
            ("law_neocameralism", "approve"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_colonization": [("law_neocolonialism", "strongly_approve")],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "neutral"),
            ("law_ban_on_genetic_modification", "disapprove"),
            ("law_corporate_genetic_licensing", "strongly_approve"),
            ("law_open_source_genetics", "neutral"),
            ("law_state_eugenics_program", "neutral"),
        ],
        "lawgroup_bureaucracy": [
            ("law_contracted_administration", "approve"),
            ("law_communal_administration", "disapprove"),
            ("law_appointed_bureaucrats", "approve"),
            ("law_elected_bureaucrats", "disapprove"),
            ("law_hereditary_bureaucrats", "disapprove"),
            ("law_automated_bureaucracy", "neutral"),
            ("law_military_bureaucrats", "disapprove"),
        ],
    },
    "ideology_patriarchal": {
        "lawgroup_LGBTQ_rights": lgbtq_dislike,
        "lawgroup_rights_of_women": [("law_protected_class", "strongly_disapprove")],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_approve"),
            ("law_pro_natalist_subsidies", "approve"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
    },
    "ideology_patriarchal_suffrage": {
        "lawgroup_rights_of_women": [("law_protected_class", "disapprove")],
        "lawgroup_LGBTQ_rights": lgbtq_dislike,
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_approve"),
            ("law_pro_natalist_subsidies", "approve"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
    },
    "ideology_feminist": {
        "lawgroup_LGBTQ_rights": lgbtq_love,
        "lawgroup_rights_of_women": [
            ("law_womens_suffrage", "approve"),
            ("law_protected_class", "strongly_approve"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_disapprove"),
            ("law_pro_natalist_subsidies", "strongly_disapprove"),
            ("law_state_sponsored_family_planning", "strongly_approve"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "approve"),
        ],
    },
    "ideology_feminist_ig": {
        "lawgroup_LGBTQ_rights": lgbtq_love,
        "lawgroup_rights_of_women": [
            ("law_women_own_property", "disapprove"),
            ("law_women_in_the_workplace", "neutral"),
            ("law_womens_suffrage", "approve"),
            ("law_protected_class", "strongly_approve"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_disapprove"),
            ("law_pro_natalist_subsidies", "strongly_disapprove"),
            ("law_state_sponsored_family_planning", "strongly_approve"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "approve"),
        ],
    },
    "ideology_humanitarian": {
        "lawgroup_LGBTQ_rights": lgbtq_love,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_rules_of_war": liberal_rules_of_war,
        "lawgroup_right_to_information": anti_secrecy,
        "lawgroup_rights_of_women": [("law_protected_class", "strongly_approve")],
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "+"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "+"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "--"
        ),
        "lawgroup_minority_rights": minority_love,
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "neutral"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "approve"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "neutral"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "disapprove"),
            ("law_local_police", "neutral"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "strongly_disapprove"),
        ],
    },
    "ideology_humanitarian_royalist": {
        "lawgroup_LGBTQ_rights": lgbtq_love,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_rights_of_women": [("law_protected_class", "strongly_approve")],
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "+"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "+"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "-"
        ),
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_minority_rights": minority_love,
    },
    "ideology_reactionary": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_LGBTQ_rights": lgbtq_hate,
        "lawgroup_right_to_information": pro_secrecy,
        "lawgroup_criminal_justice": regressive_criminal_justice,
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "++"
        ),
        "lawgroup_ministry_of_the_environment": ministry_constructor(
            "ministry_of_the_environment", "-"
        ),
        "lawgroup_resource_transition": transition_constructor("-"),
        "lawgroup_ministry_of_culture": ministry_constructor(
            "ministry_of_culture", "+"
        ),
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["-", "+"]
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "--"
        ),
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "+"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "-"
        ),
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_minority_rights": minority_dislike,
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "disapprove"),
            ("law_donation_limits", "approve"),
            ("law_publicly_funded_elections", "disapprove"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "neutral"),
            ("law_ban_on_genetic_modification", "approve"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "neutral"),
            ("law_state_eugenics_program", "disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_approve"),
            ("law_pro_natalist_subsidies", "approve"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "neutral"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_language_policy": language_traditionalist,
        "lawgroup_antitrust": antitrust_traditional,
    },
    "ideology_theocrat": {
        "lawgroup_LGBTQ_rights": lgbtq_hate,
        "lawgroup_rules_of_war": traditional_rules_of_war,
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "++"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "+"
        ),
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
    },
    "ideology_republican": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "approve"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
    },
    "ideology_republican_paternalistic": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "approve"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_state_power": [
            ("law_feudal_contracts", "disapprove"),
            ("law_unitary_state", "neutral"),
            ("law_federal_system", "approve"),
            ("law_devolution", "disapprove"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "approve"),
            ("law_donation_limits", "disapprove"),
            ("law_publicly_funded_elections", "strongly_disapprove"),
        ],
        "lawgroup_financial_regulation": finreg_paternalistic,
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "strongly_approve"),
            ("law_ban_on_genetic_modification", "approve"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "disapprove"),
            ("law_state_eugenics_program", "strongly_disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "approve"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "neutral"),
        ],
        "lawgroup_policing": private_policing_disapprove,
    },
    "ideology_communist": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_welfare": [
            ("law_no_social_security", "strongly_disapprove"),
            ("law_poor_laws", "strongly_disapprove"),
            ("law_wage_subsidies", "disapprove"),
            ("law_old_age_pension", "neutral"),
            ("law_universal_basic_income", "approve"),
            ("law_post-scarcity", "strongly_approve"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "strongly_disapprove"),
            ("law_donation_limits", "approve"),
            ("law_publicly_funded_elections", "strongly_approve"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "disapprove"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "approve"),
            ("law_population_control_measures", "disapprove"),
            ("law_communal_child_rearing", "neutral"),
        ],
        "lawgroup_language_policy": language_reformist,
        "lawgroup_antitrust": antitrust_command_coop,
        "lawgroup_bureaucracy": [
            ("law_contracted_administration", "disapprove"),
            ("law_communal_administration", "approve"),
            ("law_appointed_bureaucrats", "neutral"),
            ("law_elected_bureaucrats", "approve"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_automated_bureaucracy", "neutral"),
            ("law_military_bureaucrats", "strongly_disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "neutral"),
            ("law_local_police", "approve"),
            ("law_dedicated_police", "neutral"),
            ("law_militarized_police", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_army_model": pmc_strongly_disapprove,
    },
    "ideology_scholar_paternalistic": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_state_power": [
            ("law_feudal_contracts", "disapprove"),
            ("law_unitary_state", "strongly_approve"),
            ("law_federal_system", "neutral"),
            ("law_devolution", "disapprove"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "approve"),
            ("law_donation_limits", "disapprove"),
            ("law_publicly_funded_elections", "strongly_disapprove"),
        ],
        "lawgroup_financial_regulation": finreg_paternalistic,
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "strongly_approve"),
            ("law_ban_on_genetic_modification", "approve"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "disapprove"),
            ("law_state_eugenics_program", "strongly_disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_approve"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "strongly_disapprove"),
            ("law_contracted_administration", "disapprove"),
            ("law_communal_administration", "strongly_disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove,
    },
    "ideology_junker_paternalistic": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_state_power": [
            ("law_feudal_contracts", "approve"),
            ("law_unitary_state", "strongly_approve"),
            ("law_federal_system", "neutral"),
            ("law_devolution", "disapprove"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "approve"),
            ("law_donation_limits", "disapprove"),
            ("law_publicly_funded_elections", "strongly_disapprove"),
        ],
        "lawgroup_financial_regulation": finreg_paternalistic,
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "strongly_approve"),
            ("law_ban_on_genetic_modification", "approve"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "disapprove"),
            ("law_state_eugenics_program", "strongly_disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "approve"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove,
    },
    "ideology_papal_paternalistic": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_state_power": [
            ("law_feudal_contracts", "neutral"),
            ("law_unitary_state", "approve"),
            ("law_federal_system", "neutral"),
            ("law_devolution", "disapprove"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "approve"),
            ("law_donation_limits", "disapprove"),
            ("law_publicly_funded_elections", "strongly_disapprove"),
        ],
        "lawgroup_financial_regulation": finreg_paternalistic,
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "strongly_approve"),
            ("law_ban_on_genetic_modification", "approve"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "disapprove"),
            ("law_state_eugenics_program", "strongly_disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_approve"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove,
    },
    "ideology_papal_moralist": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
    },
    "ideology_confucian": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
    },
    "ideology_bakufu": {
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_shinto_moralist": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    "ideology_caudillismo": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "approve"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "neutral"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_buddhist_moralist": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_inheritance": reform_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
    },
    "ideology_hindu_moralist": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_inheritance": moderate_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
    },
    "ideology_sikh_moralist": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_inheritance": reform_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
            ("law_monarchy", "approve"),
            ("law_social_monarchy", "approve"),
            ("law_theocracy", "approve"),
            ("law_chiefdom", "neutral"),
            ("law_presidential_republic", "neutral"),
            ("law_parliamentary_republic", "neutral"),
            ("law_corporate_state", "neutral"),
            ("law_council_republic", "strongly_disapprove"),
        ],
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
    },
    "ideology_heavenly_kingdom_theocratic": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
    },
    "ideology_orleanist": {
        "lawgroup_inheritance": reform_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    "ideology_legitimist": {
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_bonapartist": {
        "lawgroup_inheritance": bonapartist_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_navy_model": [
            ("law_littoral_defense", "disapprove"),
            ("law_auxiliary_fleet", "approve"),
        ],
    },
    # DEAD KEY, kept commented rather than deleted. `ideology_atheist` matches
    # no ideology in vanilla 1.14 — nothing under common/ideologies/ is named
    # for atheism, secularism or irreligion at all — so apply_ideologies skipped
    # it and this stance has never been written. Found by the unmatched-key
    # report that regenerate() now returns; left here as a record of the intent
    # in case the right target turns up. Uncommenting it without renaming the
    # key puts the reload back to one standing warning.
    # "ideology_atheist": {
    #     "lawgroup_ministry_of_religion": ministry_constructor(
    #         "ministry_of_religion", "-"
    #     ),
    #     "lawgroup_governance_principles": [
    #         ("law_neocameralism", "neutral"),
    #         ("law_direct_democracy", "neutral"),
    #     ],
    # },
    "ideology_republican_leader": {
        "lawgroup_inheritance": reform_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "neutral"),
        ],
    },
    "ideology_royalist": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
    },
    "ideology_jacksonian_democrat": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
    },
    "ideology_positivist": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_approve"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "disapprove"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "approve"),
            ("law_population_control_measures", "strongly_approve"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "strongly_approve"),
            ("law_contracted_administration", "disapprove"),
        ],
    },
    "ideology_russian_patriarch": {
        "lawgroup_rights_of_women": [("law_protected_class", "strongly_disapprove")],
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_orthodox_patriarch": {
        "lawgroup_rights_of_women": [("law_protected_class", "strongly_disapprove")],
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_oriental_orthodox_patriarch": {
        "lawgroup_rights_of_women": [("law_protected_class", "strongly_disapprove")],
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_authoritarian": {
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "++"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "++"
        ),
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_criminal_justice": authoritarian_criminal_justice,
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "strongly_disapprove"),
            ("law_local_police", "neutral"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "strongly_approve"),
        ],
    },
    "ideology_austrian_hegemony": {
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "++"
        ),
    },
    "ideology_ethno_nationalist": {
        "lawgroup_minority_rights": minority_hate,
    },
    "ideology_anti_clerical": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "--"
        ),
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "neutral"),
        ],
    },
    "ideology_pious": {
        "lawgroup_rules_of_war": moderate_rules_of_war,
        "lawgroup_ministry_of_foreign_affairs": ministry_constructor(
            "ministry_of_foreign_affairs", "+"
        ),
        "lawgroup_ministry_of_war": ministry_constructor("ministry_of_war", "-"),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "+"
        ),
        "lawgroup_state_power": [
            ("law_feudal_contracts", "neutral"),
            ("law_unitary_state", "approve"),
            ("law_federal_system", "neutral"),
            ("law_devolution", "disapprove"),
        ],
    },
    "ideology_isolationist": {
        # Rural Folk's third baseline, so that section 13's Cross-of-Gold row is
        # actually felt: ideology_particularist already carries simple_currency
        # from earlier mod work, which on its own cancels ideology_agrarian's
        # stance on gold and on fiat and leaves the one interest group the row
        # is named for with no opinion at all. This is not a stance borrowed to
        # win an argument — a convertibility promise binds the rate dial to an
        # external discipline nobody at home voted for, and ties the money
        # supply to other countries' gold flows, which is what an isolationist
        # objects to on its own terms. ideology_isolationist is
        # held by NO other interest group, as a baseline or a character
        # ideology, and is never swapped out, so this reaches Rural Folk and
        # nothing else.
        "lawgroup_monetary_policy": cross_of_gold_currency,
        "lawgroup_ministry_of_foreign_affairs": ministry_constructor(
            "ministry_of_foreign_affairs", "--"
        ),
        "lawgroup_ministry_of_commerce": ministry_constructor(
            "ministry_of_commerce", "-"
        ),
        "lawgroup_ministry_of_international_aid": ministry_constructor(
            "ministry_of_international_aid", "-"
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "-"
        ),
        "lawgroup_colonization": [("law_neocolonialism", "neutral")],
        "lawgroup_navy_model": [
            ("law_littoral_defense", "approve"),
            ("law_auxiliary_fleet", "disapprove"),
        ],
    },
    "ideology_agrarian": {
        "lawgroup_monetary_policy": cross_of_gold_currency,
        "lawgroup_ministry_of_the_environment": ministry_constructor(
            "ministry_of_the_environment", "+"
        ),
        "lawgroup_resource_transition": transition_constructor("+0"),
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["+", "-"]
        ),
        "lawgroup_ministry_of_urban_planning": ministry_constructor(
            "ministry_of_urban_planning", "-"
        ),
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "-"
        ),
        "lawgroup_inheritance": reform_inheritance,
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "neutral"),
            ("law_ban_on_genetic_modification", "approve"),
            ("law_corporate_genetic_licensing", "disapprove"),
            ("law_open_source_genetics", "neutral"),
            ("law_state_eugenics_program", "disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "approve"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "disapprove"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
    },
    "ideology_constitutionalist": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "approve"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "approve"),
            ("law_liquid_democracy", "approve"),
        ],
    },
    "ideology_corporatist_leader": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_welfare": [
            ("law_universal_basic_income", "disapprove"),
            ("law_post-scarcity", "neutral"),
        ],
    },
    "ideology_agrarian_jeffersonian": {
        "lawgroup_monetary_policy": cross_of_gold_currency,
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_ministry_of_the_environment": ministry_constructor(
            "ministry_of_the_environment", "+"
        ),
        "lawgroup_resource_transition": transition_constructor("+0"),
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["+", "-"]
        ),
        "lawgroup_inheritance": reform_inheritance,
    },
    "ideology_integralist": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "+"
        ),
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove,
    },
    "ideology_liberal_leader": {
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "neutral"),
        ],
        "lawgroup_minority_rights": minority_like,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "neutral"),
        ],
    },
    "ideology_despotic_utopian": {
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_approve"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_minority_rights": minority_love,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "approve"),
            ("law_appointed_bureaucrats", "approve"),
            ("law_elected_bureaucrats", "disapprove"),
            ("law_hereditary_bureaucrats", "disapprove"),
            ("law_communal_administration", "disapprove"),
            ("law_contracted_administration", "disapprove"),
            ("law_military_bureaucrats", "neutral"),
        ],
    },
    "ideology_absolutist_movement": {
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
    },
    "ideology_royalist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
    },
    "ideology_labor_movement": {
        "lawgroup_welfare": [
            ("law_no_social_security", "strongly_disapprove"),
            ("law_poor_laws", "strongly_disapprove"),
            ("law_wage_subsidies", "disapprove"),
            ("law_old_age_pension", "neutral"),
            ("law_universal_basic_income", "approve"),
            ("law_post-scarcity", "strongly_approve"),
        ],
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["++", "--"]
        ),
        "lawgroup_inheritance": communist_inheritance,
        "lawgroup_intellectual_property": communal_ip_laws,
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "neutral"),
            ("law_state_controlled_internet", "neutral"),
            ("law_net_neutrality", "approve"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "neutral"),
            ("law_ban_on_genetic_modification", "neutral"),
            ("law_corporate_genetic_licensing", "strongly_disapprove"),
            ("law_open_source_genetics", "approve"),
            ("law_state_eugenics_program", "disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "neutral"),
            ("law_local_police", "neutral"),
            ("law_dedicated_police", "neutral"),
            ("law_militarized_police", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
    },
    # 1.15 took the welfare block off the Socialist movement (its reformist
    # and revolutionary cores, State Socialist and Revolutionary Socialist,
    # carry the economics), so the mod's welfare stances moved to the State
    # Socialist core below.
    "ideology_socialist_movement": {
        "lawgroup_inheritance": socialist_movement_inheritance,
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["++", "--"]
        ),
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        # Unregulated Donations is the law of every country with a voting
        # franchise from 1836 until Mass Media or Keynesian Economics (era 6),
        # and No Campaign Finance Laws is barred to them, so a stance on it is
        # activism nothing can answer while Reform or Revolution runs (+0.075
        # at strongly_disapprove; see AUTOMATION_LISTS "socialist_movement").
        # Neutral, below the two laws the movement still backs.
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "neutral"),
            ("law_donation_limits", "approve"),
            ("law_publicly_funded_elections", "strongly_approve"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "disapprove"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "approve"),
            ("law_population_control_measures", "disapprove"),
            ("law_communal_child_rearing", "neutral"),
        ],
        "lawgroup_language_policy": language_reformist,
        "lawgroup_antitrust": antitrust_command_coop,
        "lawgroup_bureaucracy": [
            ("law_contracted_administration", "disapprove"),
            ("law_appointed_bureaucrats", "neutral"),
            ("law_elected_bureaucrats", "approve"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_automated_bureaucracy", "neutral"),
            ("law_communal_administration", "approve"),
            ("law_military_bureaucrats", "strongly_disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "neutral"),
            ("law_local_police", "approve"),
            ("law_dedicated_police", "neutral"),
            ("law_militarized_police", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_army_model": pmc_strongly_disapprove,
    },
    "ideology_communist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["++", "--"]
        ),
        "lawgroup_inheritance": communist_inheritance,
        "lawgroup_intellectual_property": communal_ip_laws,
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_disapprove"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "neutral"),
            ("law_population_control_measures", "disapprove"),
            ("law_communal_child_rearing", "approve"),
        ],
        "lawgroup_language_policy": language_reformist,
        "lawgroup_antitrust": antitrust_command_coop,
        "lawgroup_policing": private_policing_strongly_disapprove + [
            ("law_no_police", "neutral"),
            ("law_local_police", "approve"),
            ("law_dedicated_police", "neutral"),
            ("law_militarized_police", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "disapprove"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_army_model": pmc_strongly_disapprove,
    },
    "ideology_anarchist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "strongly_approve"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "--"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "--"
        ),
        "lawgroup_minority_rights": minority_love,
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "disapprove"),
            ("law_pro_natalist_subsidies", "strongly_disapprove"),
            ("law_state_sponsored_family_planning", "approve"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "approve"),
        ],
        "lawgroup_language_policy": language_technologist,
        "lawgroup_antitrust": antitrust_command_coop,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_bureaucracy": [
            ("law_appointed_bureaucrats", "disapprove"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_policing": private_policing_strongly_disapprove,
    },
    "ideology_revolutionary_socialist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "disapprove"),
        ],
        "lawgroup_minority_rights": minority_love,
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "disapprove"),
            ("law_ban_on_genetic_modification", "disapprove"),
            ("law_corporate_genetic_licensing", "neutral"),
            ("law_open_source_genetics", "approve"),
            ("law_state_eugenics_program", "approve"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_disapprove"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "approve"),
            ("law_population_control_measures", "approve"),
            ("law_communal_child_rearing", "strongly_approve"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "strongly_disapprove"),
            ("law_local_police", "disapprove"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "approve"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_army_model": pmc_strongly_disapprove,
    },
    "ideology_fascist_movement": {
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "++"
        ),
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_minority_rights": minority_hate,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_state_power": [
            ("law_feudal_contracts", "strongly_disapprove"),
            ("law_unitary_state", "strongly_approve"),
            ("law_federal_system", "disapprove"),
            ("law_devolution", "strongly_disapprove"),
        ],
        "lawgroup_electoral_finance": [
            ("law_no_campaign_finance_laws", "neutral"),
            ("law_unregulated_donations", "approve"),
            ("law_donation_limits", "neutral"),
            ("law_publicly_funded_elections", "disapprove"),
        ],
        "lawgroup_financial_regulation": finreg_fascist,
        "lawgroup_internet_governance": [
            ("law_no_internet_policy", "neutral"),
            ("law_unregulated_internet", "disapprove"),
            ("law_state_controlled_internet", "strongly_approve"),
            ("law_net_neutrality", "neutral"),
        ],
        "lawgroup_genetic_rights": [
            ("law_traditional_heredity", "disapprove"),
            ("law_ban_on_genetic_modification", "neutral"),
            ("law_corporate_genetic_licensing", "neutral"),
            ("law_open_source_genetics", "disapprove"),
            ("law_state_eugenics_program", "strongly_approve"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "approve"),
            ("law_pro_natalist_subsidies", "strongly_approve"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "strongly_approve"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
        "lawgroup_language_policy": language_ethno_nationalist,
        "lawgroup_antitrust": antitrust_corporatist_nat,
        "lawgroup_criminal_justice": fascist_criminal_justice,
        "lawgroup_army_model": [
            ("law_private_military_contractors", "strongly_disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove,
    },
    "ideology_corporatist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_welfare": [
            ("law_no_social_security", "disapprove"),
            ("law_poor_laws", "neutral"),
            ("law_wage_subsidies", "approve"),
            ("law_old_age_pension", "neutral"),
            ("law_universal_basic_income", "disapprove"),
            ("law_post-scarcity", "approve"),
        ],
    },
    "ideology_liberal_movement": {
        "lawgroup_inheritance": liberal_movement_inheritance,
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_financial_regulation": finreg_liberal,
        "lawgroup_language_policy": language_pluralist,
        "lawgroup_antitrust": antitrust_ordoliberal,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "neutral"),
        ],
    },
    "ideology_radical_movement": {
        "lawgroup_inheritance": radical_movement_inheritance,
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "strongly_approve"),
        ],
        "lawgroup_minority_rights": minority_love,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_approve"),
        ],
        "lawgroup_ministry_of_propaganda": ministry_constructor(
            "ministry_of_propaganda", "--"
        ),
        "lawgroup_ministry_of_thought_control": ministry_constructor(
            "ministry_of_thought_control", "--"
        ),
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "-"
        ),
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "-"
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "+"
        ),
        "lawgroup_language_policy": language_pluralist,
        "lawgroup_antitrust": antitrust_ordoliberal,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_bureaucracy": [
            ("law_communal_administration", "approve"),
            ("law_appointed_bureaucrats", "disapprove"),
            ("law_elected_bureaucrats", "strongly_approve"),
            ("law_hereditary_bureaucrats", "strongly_disapprove"),
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "disapprove"),
            ("law_military_bureaucrats", "disapprove"),
        ],
        "lawgroup_policing": private_policing_disapprove + [
            ("law_no_police", "neutral"),
            ("law_local_police", "disapprove"),
            ("law_dedicated_police", "approve"),
            ("law_militarized_police", "strongly_disapprove"),
        ],
    },
    "ideology_liberal_republican_movement": {
        "lawgroup_inheritance": liberal_movement_inheritance,
        "lawgroup_criminal_justice": progressive_criminal_justice,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "neutral"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "neutral"),
        ],
    },
    "ideology_national_liberal_movement": {
        "lawgroup_inheritance": liberal_movement_inheritance,
        "lawgroup_criminal_justice": moderate_criminal_justice,
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
    },
    "ideology_land_reformer_movement": {
        "lawgroup_inheritance": land_reform_movement_inheritance,
    },
    "ideology_nihilist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "approve"),
        ],
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "--"
        ),
    },
    "ideology_positivist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_approve"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "-"
        ),
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "strongly_approve"),
            ("law_contracted_administration", "disapprove"),
        ],
    },
    "ideology_feminist_movement": {
        "lawgroup_LGBTQ_rights": lgbtq_love,
        "lawgroup_rights_of_women": [
            ("law_women_own_property", "disapprove"),
            ("law_women_in_the_workplace", "neutral"),
            ("law_womens_suffrage", "approve"),
            ("law_protected_class", "strongly_approve"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_disapprove"),
            ("law_pro_natalist_subsidies", "strongly_disapprove"),
            ("law_state_sponsored_family_planning", "strongly_approve"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "approve"),
        ],
    },
    "ideology_reactionary_movement": {
        "lawgroup_LGBTQ_rights": lgbtq_hate,
        "lawgroup_right_to_information": pro_secrecy,
        "lawgroup_criminal_justice": regressive_criminal_justice,
        "lawgroup_ministry_of_intelligence_and_security": ministry_constructor(
            "ministry_of_intelligence_and_security", "++"
        ),
        "lawgroup_ministry_of_the_environment": ministry_constructor(
            "ministry_of_the_environment", "-"
        ),
        "lawgroup_resource_transition": transition_constructor("-"),
        "lawgroup_ministry_of_culture": ministry_constructor(
            "ministry_of_culture", "+"
        ),
        "lawgroup_ministry_of_labor": ministry_constructor_typed(
            "ministry_of_labor", ["pro_labor", "pro_capital"], ["-", "+"]
        ),
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "--"
        ),
        "lawgroup_minority_rights": minority_dislike,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "strongly_approve"),
            ("law_pro_natalist_subsidies", "approve"),
            ("law_state_sponsored_family_planning", "disapprove"),
            ("law_population_control_measures", "neutral"),
            ("law_communal_child_rearing", "strongly_disapprove"),
        ],
    },
    # --- the Modernizer family and the national bank -----------------------
    # A central bank is the signature institution of state-led modernisation:
    # it is what lets a government borrow cheaply, fund industry and manage a
    # currency it issues itself. ideology_modernizer already reads as that
    # programme (interventionism approved, traditionalism and the extraction
    # economy strongly disapproved, compulsory schooling approved), and
    # law_national_bank is in any case disallowed by law_traditionalism, which
    # this ideology already refuses. Making it a signature position rather than
    # a mild preference is the point: strongly_approve, so a Modernizer interest
    # group pushes for the bank the way it pushes for schools.
    #
    # ideology_regenerator is vanilla's Portuguese flavour of the same ideology
    # and ideology_modernizer_leader its character form, so both take the same
    # stance; the movement variant already had an entry and gains it here too.
    # This is the opposite case to the hard-money note at the bottom of this
    # file: there, copying a reactionary stance onto the Bhadralok's Modernizer
    # would have been wrong, because the stance was not a modernizer's. This one
    # is.
    "ideology_modernizer": {
        "lawgroup_national_bank": ministry_constructor("national_bank", "++"),
    },
    "ideology_regenerator": {
        "lawgroup_national_bank": ministry_constructor("national_bank", "++"),
    },
    "ideology_modernizer_leader": {
        "lawgroup_national_bank": ministry_constructor("national_bank", "++"),
    },
    # ideology_modernizer_movement_2, NOT ideology_modernizer_movement: vanilla
    # splits the moderniser movement into a _1 ("only the most crucial laws")
    # and a _2 ("less crucial but still important"), and the unsuffixed key this
    # entry used to carry matches no vanilla ideology at all, so its
    # ministry_of_science stance had silently never been applied —
    # apply_ideologies skips a key it cannot find. The bank and the science
    # ministry are both second-tier asks for a movement, so they go on _2 beside
    # the schools and child-labour stances vanilla already put there.
    "ideology_modernizer_movement_2": {
        "lawgroup_ministry_of_science": ministry_constructor(
            "ministry_of_science", "+"
        ),
        "lawgroup_national_bank": ministry_constructor("national_bank", "++"),
    },
    "ideology_traditionalist_movement": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "++"
        ),
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_state_power": [
            ("law_feudal_contracts", "strongly_approve"),
            ("law_unitary_state", "disapprove"),
            ("law_federal_system", "neutral"),
            ("law_devolution", "approve"),
        ],
        "lawgroup_rights_of_women": [
            ("law_protected_class", "strongly_disapprove"),
        ],
    },
    "ideology_traditionalist_minoritarian_movement": {
        "lawgroup_ministry_of_religion": ministry_constructor(
            "ministry_of_religion", "+"
        ),
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_state_power": [
            ("law_feudal_contracts", "approve"),
            ("law_unitary_state", "disapprove"),
            ("law_federal_system", "neutral"),
            ("law_devolution", "strongly_approve"),
        ],
        "lawgroup_rights_of_women": [
            ("law_protected_class", "strongly_disapprove"),
        ],
    },
    "ideology_ethno_nationalist_movement": {
        "lawgroup_minority_rights": minority_hate,
    },
    "ideology_pluralist_movement_1": {
        "lawgroup_minority_rights": minority_pluralist,
    },
    "ideology_pluralist_movement_2": {
        "lawgroup_minority_rights": minority_pluralist,
    },
    "ideology_pluralist_movement_3": {
        "lawgroup_minority_rights": minority_pluralist,
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "+"
        ),
    },
    "ideology_pluralist_movement_4": {
        "lawgroup_minority_rights": minority_love,
        "lawgroup_ministry_of_refugee_affairs": ministry_constructor(
            "ministry_of_refugee_affairs", "++"
        ),
    },
    "ideology_utilitarian_movement": {
        "lawgroup_rights_of_women": [("law_protected_class", "strongly_approve")],
        "lawgroup_minority_rights": minority_love,
    },
    "ideology_orleanist_movement": {
        "lawgroup_inheritance": reform_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    "ideology_bonapartist_movement": {
        "lawgroup_inheritance": bonapartist_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_navy_model": [
            ("law_littoral_defense", "disapprove"),
            ("law_auxiliary_fleet", "approve"),
        ],
    },
    "ideology_legitimist_movement": {
        "lawgroup_inheritance": traditional_inheritance,
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    # --- monetary_policy_design.md section 13: the country-flavoured
    # landowner ideologies ---------------------------------------------------
    # These carry no modification of their own; they are here only so that
    # section 13's hard-money stance survives the ideology swaps the interest
    # groups perform on themselves. common/interest_groups/00_landowners.txt
    # removes ideology_paternalistic and adds one of junker / papal / scholar /
    # republican / magnatial / japan / carlist / moderantist depending on the
    # country, and removes ideology_hierarchic for ideology_japan_hierarchic in
    # Japan. A stance placed only on the two baselines would therefore be
    # missing in Prussia, the Papal States, China, Poland-Hungary, Spain and
    # Japan — exactly the countries whose landowners are most at home in a
    # Cross-of-Gold argument. The four paternalistic variants already in this
    # file get the same stance through their own entries above.
    #
    # ideology_modernizer, the Bhadralok's replacement for
    # ideology_reactionary, is DELIBERATELY not in this list: hard money is a
    # reactionary's position, not a modernizer's, and copying the stance onto
    # the variant only because the baseline had it would be the wrong answer in
    # the one place it changes anything.
    "ideology_hierarchic": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_welfare": [
            ("law_universal_basic_income", "strongly_disapprove"),
            ("law_post-scarcity", "disapprove"),
        ],
    },
    "ideology_japan_hierarchic": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_welfare": [
            ("law_universal_basic_income", "strongly_disapprove"),
            ("law_post-scarcity", "disapprove"),
        ],
    },
    "ideology_japan_paternalistic": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_magnatial": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_carlist_ig": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
            ("law_communal_administration", "strongly_disapprove"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_moderantist": {
        "lawgroup_monetary_policy": simple_currency,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    # --- Stances on the laws the mod adds to vanilla law groups, for vanilla
    # ideologies with no other modification. A law a block leaves out is
    # implicitly neutral, so a group that disapproves of the current law backs
    # enacting it; ideology_lawgroup_audit.py requires each vanilla block to
    # name the laws the mod adds to its group. Each touches a vanilla block, so
    # apply_ideologies.py writes it as a REPLACE of vanilla's whole entry.
    "ideology_japan_hierarchic_2": {
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_welfare": [
            ("law_universal_basic_income", "strongly_disapprove"),
            ("law_post-scarcity", "disapprove"),
        ],
    },
    "ideology_meiji_restorationist_movement_daijoi": {
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_navy_model": [
            ("law_littoral_defense", "disapprove"),
            ("law_auxiliary_fleet", "approve"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    "ideology_meiji_restorationist_movement_shojoi": {
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_navy_model": [
            ("law_littoral_defense", "approve"),
            ("law_auxiliary_fleet", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    "ideology_mitogaku": {
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_navy_model": [
            ("law_littoral_defense", "approve"),
            ("law_auxiliary_fleet", "disapprove"),
        ],
    },
    "ideology_shojoi": {
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_navy_model": [
            ("law_littoral_defense", "approve"),
            ("law_auxiliary_fleet", "disapprove"),
        ],
    },
    "ideology_modernizer_movement_1": {
        "lawgroup_army_model": [
            ("law_private_military_contractors", "neutral"),
        ],
    },
    "ideology_sikh_militancy": {
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_colonization": [
            ("law_neocolonialism", "neutral"),
        ],
    },
    "ideology_tokugawa_loyalist_movement": {
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_navy_model": [
            ("law_littoral_defense", "approve"),
            ("law_auxiliary_fleet", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_tokugawa_loyalist_movement_2": {
        "lawgroup_army_model": [
            ("law_private_military_contractors", "disapprove"),
        ],
        "lawgroup_navy_model": [
            ("law_littoral_defense", "approve"),
            ("law_auxiliary_fleet", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_carlist_ig_2": {
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
            ("law_communal_administration", "strongly_disapprove"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_cartist": {
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_enclavist": {
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "neutral"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "neutral"),
        ],
    },
    "ideology_hindu_moralist_british_india": {
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
    },
    "ideology_carlist": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_carlist_2": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_carlist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_carlist_movement_2": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_miguelist": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_miguelist_2": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_miguelist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_miguelist_movement_2": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_conservative_praetorian": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_liberal_praetorian": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    "ideology_ibadi_imamate": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_rights_of_women": [
            ("law_protected_class", "strongly_disapprove"),
        ],
    },
    "ideology_ibadi_shura": {
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    "ideology_integralist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_montenegrin_moralist": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_nihilist": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "approve"),
        ],
    },
    "ideology_rangaku": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "neutral"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "approve"),
        ],
    },
    "ideology_technocratic": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "approve"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "strongly_approve"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_utopian": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "strongly_approve"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_approve"),
        ],
        "lawgroup_family_reproductive_policy": [
            ("law_traditional_family_structure", "disapprove"),
            ("law_pro_natalist_subsidies", "neutral"),
            ("law_state_sponsored_family_planning", "approve"),
            ("law_population_control_measures", "strongly_disapprove"),
            ("law_communal_child_rearing", "strongly_approve"),
        ],
    },
    "ideology_military_absolutist": {
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
        "lawgroup_navy_model": navy_imperialist,
    },
    "ideology_colonialist": {
        "lawgroup_colonization": [
            ("law_neocolonialism", "approve"),
        ],
    },
    "ideology_pro_slavery_colonial_movement": {
        "lawgroup_colonization": [
            ("law_neocolonialism", "disapprove"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "approve"),
        ],
    },
    "ideology_ilustrado": {
        "lawgroup_rights_of_women": [
            ("law_protected_class", "neutral"),
        ],
        "lawgroup_policing": [
            ("law_private_policing", "neutral"),
        ],
    },
    "ideology_traditionalist_minoritarian": {
        "lawgroup_rights_of_women": [
            ("law_protected_class", "strongly_disapprove"),
        ],
    },
    "ideology_utilitarian_leader": {
        "lawgroup_rights_of_women": [
            ("law_protected_class", "approve"),
        ],
    },
    "ideology_utilitarian_millian": {
        "lawgroup_rights_of_women": [
            ("law_protected_class", "strongly_approve"),
        ],
    },
    "ideology_corporatist": {
        "lawgroup_welfare": [
            ("law_universal_basic_income", "disapprove"),
            ("law_post-scarcity", "neutral"),
        ],
    },
    "ideology_malthusian": {
        "lawgroup_welfare": [
            ("law_universal_basic_income", "strongly_disapprove"),
            ("law_post-scarcity", "strongly_disapprove"),
        ],
    },
    "ideology_oligarchic": {
        "lawgroup_welfare": [
            ("law_universal_basic_income", "strongly_disapprove"),
            ("law_post-scarcity", "disapprove"),
        ],
    },
    "ideology_pro_slavery_movement": {
        "lawgroup_policing": [
            ("law_private_policing", "approve"),
        ],
    },
    "ideology_slave_revolt_movement": {
        "lawgroup_policing": [
            ("law_private_policing", "strongly_disapprove"),
        ],
    },
    "ideology_sovereignist": {
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_sovereignist_leader": {
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    "ideology_sovereignist_movement": {
        "lawgroup_policing": [
            ("law_private_policing", "disapprove"),
        ],
    },
    # --- Vanilla 1.15's new ideologies ---
    # Each names the mod's laws in the law groups its vanilla blocks cover
    # (the ideology_lawgroup audit). The stances follow the ideology's own
    # vanilla stances in the group and its nearest older ideology here.
    # Russian state socialists, set as a socialist movement's core after a
    # reformist victory: the welfare state the mod's Socialist movement backed
    # until 1.15 moved its welfare block here.
    "ideology_state_socialist_movement": {
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "approve"),
        ],
        "lawgroup_welfare": [
            ("law_universal_basic_income", "approve"),
            ("law_post-scarcity", "strongly_approve"),
        ],
    },
    # The Tsarist and Autocratic ideologies (the Armed Forces and the
    # Intelligentsia in Russia) and the two Tsarist movements: the
    # absolutist movement's stances on the mod's governance laws.
    "ideology_tsarist": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_autocratic": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_tsarist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    # Constitutional tsarists accept landed and wealth voting: the
    # constitutional monarchists' (Orleanist) stances.
    "ideology_tsarist_constitutional_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "disapprove"),
        ],
    },
    # Monarchist frontier hosts who settle the internal frontier.
    "ideology_cossack_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_colonization": [
            ("law_neocolonialism", "neutral"),
        ],
    },
    # Liberal and conservative anti-communists: for elections and private
    # enterprise, against councils.
    "ideology_anti_communist_movement": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "neutral"),
            ("law_direct_democracy", "strongly_disapprove"),
        ],
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "disapprove"),
            ("law_liquid_democracy", "neutral"),
        ],
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "approve"),
        ],
        "lawgroup_army_model": pmc_disapprove,
    },
    # The Nomenklatura's three (the Intelligentsia under a council republic)
    # and the Militant and Disciplinarian ideologies of the communist
    # paths: the party-state's stances.
    "ideology_defensist": {
        "lawgroup_distribution_of_power": [
            ("law_algorithmic_governance", "neutral"),
            ("law_liquid_democracy", "strongly_disapprove"),
        ],
    },
    "ideology_managerial": {
        "lawgroup_policing": private_policing_disapprove,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "approve"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_army_model": pmc_disapprove,
    },
    "ideology_disciplinarian": {
        "lawgroup_army_model": pmc_disapprove,
        "lawgroup_navy_model": navy_defensive,
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "neutral"),
            ("law_contracted_administration", "disapprove"),
        ],
    },
    "ideology_militant": {
        "lawgroup_governance_principles": [
            ("law_neocameralism", "strongly_disapprove"),
            ("law_direct_democracy", "disapprove"),
        ],
        "lawgroup_policing": private_policing_strongly_disapprove,
    },
    # The Trade Unions' ideology under Factory Councils.
    "ideology_internationalist": {
        "lawgroup_colonization": [
            ("law_neocolonialism", "strongly_disapprove"),
        ],
    },
    # 1.15 gave the Armed Forces' Loyalist a bureaucracy block.
    "ideology_loyalist": {
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
    },
    # A religious revival's ideology (the Devout).
    "ideology_spiritual": {
        "lawgroup_bureaucracy": [
            ("law_automated_bureaucracy", "disapprove"),
            ("law_contracted_administration", "disapprove"),
        ],
        "lawgroup_army_model": pmc_disapprove,
    },
    # The Intelligentsia's Universalist (1848) and its modern form: the
    # liberal stances.
    "ideology_universalist": {
        "lawgroup_policing": private_policing_disapprove,
        "lawgroup_rights_of_women": [("law_protected_class", "disapprove")],
    },
    "ideology_universalist_modern": {
        "lawgroup_policing": private_policing_disapprove,
        "lawgroup_rights_of_women": [("law_protected_class", "disapprove")],
    },
}

for _ideology, _list in JUDICIARY_STANCES.items():
    modifications.setdefault(_ideology, {})["lawgroup_judiciary"] = JUDICIARY_LISTS[_list]

for _ideology, _list in AUTOMATION_STANCES.items():
    modifications.setdefault(_ideology, {})["lawgroup_automation_policy"] = AUTOMATION_LISTS[_list]
for _ideology, _list in BODILY_AUTONOMY_STANCES.items():
    modifications.setdefault(_ideology, {})["lawgroup_bodily_autonomy"] = BODILY_AUTONOMY_LISTS[_list]
for _ideology, _list in FRONTIER_AI_STANCES.items():
    modifications.setdefault(_ideology, {})["lawgroup_frontier_ai_control"] = FRONTIER_AI_LISTS[_list]
for _ideology, _code in CHILDRENS_RIGHTS_STANCES.items():
    modifications.setdefault(_ideology, {})["lawgroup_childrens_rights"] = [
        ("law_compulsory_secondary_education", _STANCE_CODES[_code])]
# Agrarian, the Rural Folk's, has no list in the base game: neutral on the laws up to primary school.
modifications.setdefault("ideology_agrarian", {})["lawgroup_childrens_rights"] = [
    ("law_child_labor_allowed", "neutral"),
    ("law_restricted_child_labor", "neutral"),
    ("law_compulsory_primary_school", "neutral"),
    ("law_compulsory_secondary_education", "disapprove"),
]
for _ideology, _lines in MIGRATION_STANCES.items():
    assert "lawgroup_migration" not in modifications.get(_ideology, {}), _ideology
    modifications.setdefault(_ideology, {})["lawgroup_migration"] = _lines
for _ideology, _lines in CITIZENSHIP_STANCES.items():
    assert "lawgroup_citizenship" not in modifications.get(_ideology, {}), _ideology
    modifications.setdefault(_ideology, {})["lawgroup_citizenship"] = _lines
for _ideology, _code in LABOR_ASSOCIATION_STANCES.items():
    assert "lawgroup_labour_associations" not in modifications.get(_ideology, {}), _ideology
    modifications.setdefault(_ideology, {})["lawgroup_labour_associations"] = [
        ("law_sectoral_bargaining", _STANCE_CODES[_code])]

# --- Movement ideologies and the laws no government can leave (#1824, #1832) ---
# A movement's activism takes MOVEMENT_RADICALISM_FROM_ACTIVE_LAW_STANCE
# (vanilla's -0.05) x the stance x its active_law_radicalism_multiplier from
# every law in force. The rule (movement_stances.py, "Standing grievances"): a
# movement may disapprove of a law a country can hold from 1836 only if it
# rates higher a law of the group that a country can enact within one era
# (movement_stances.GRACE_ERAS, the owner's grace) of the era in which the
# movement can first exist. Each line below broke it; the comment gives the
# movement's first era and the first era a law it rated higher opens. Each
# takes neutral_on_locked_default: neutral on that law, and every law it rated
# above it but below approve either lifted to approve or tied with it at
# neutral, with the reason. The owner's rule for those (2026-11-15): approve
# only where the law's own description (its _desc loc) makes the approval
# right for the movement, else a tie. The interest groups' ideologies keep
# their lists, so their approval still reads these stances
# (test_movement_stance_guard.py covers movements only).
LOCKED_DEFAULT_GROUPS = {
    # every country from 1836 (extra_history.txt); the first alternative at
    # Industrial Robotics, era 8 (Humanoid Robotics, era 11, until 2026-11-20)
    "law_unrestricted_automation": "lawgroup_automation_policy",
    # every country from 1836; Restorative Justice at Behaviorism (era 5),
    # Rehabilitation at Mental Health Awareness (era 10)
    "law_punishment_focused_criminal_justice": "lawgroup_criminal_justice",
    # every country from 1836; State Eugenics at Behaviorism (era 5), the rest
    # at Gene Splicing (era 8)
    "law_traditional_heredity": "lawgroup_genetic_rights",
    # the ministries' "no" laws are their groups' first: Propaganda and
    # Religion at Mass Media (era 6), Refugee Affairs at the Civil Rights
    # Movement (era 7), Intelligence and Security at Mass Surveillance (era 5)
    "law_no_ministry_of_propaganda": "lawgroup_ministry_of_propaganda",
    "law_no_ministry_of_religion": "lawgroup_ministry_of_religion",
    "law_no_ministry_of_refugee_affairs": "lawgroup_ministry_of_refugee_affairs",
    "law_no_ministry_of_intelligence_and_security": "lawgroup_ministry_of_intelligence_and_security",
}
_A, _N = "approve", "neutral"
# The descriptions the reasons quote: Robot Tax "a machine that does a
# worker's job pays toward the state ... their owners pay for the privilege";
# Human Labor Quotas "work that people can do is kept for people"; Automation
# Dividend "what the machines make belongs to everyone"; Restorative Justice
# "repairing harm caused by criminal behavior"; Rehabilitation "rehabilitation
# and reintegration of offenders into society"; Corporate Genetic Licensing
# "a profitable enterprise ... restricted to licensed corporations".
_SOCIALIST_AUTOMATION = {
    "law_robot_tax": (_A, "the owners of the machines pay for the workers they replace"),
    "law_human_labor_quotas": (_A, "the work is kept for the workers"),
}
NEUTRAL_ON_LOCKED_DEFAULT = {
    # Labor Movement (era 2) and Socialism (era 3): #1824, which also made the
    # socialists neutral on Unregulated Donations above.
    "ideology_labor_movement": {"law_unrestricted_automation": {
        "law_automation_dividend": (_A, "what the machines make goes to the workers, as everyone's"),
    }},
    "ideology_socialist_movement": {"law_unrestricted_automation": dict(_SOCIALIST_AUTOMATION)},
    # Anarchism (era 3)
    "ideology_anarchist_movement": {
        "law_unrestricted_automation": {
            "law_robot_tax": (_N, "it pays the state, which the movement would abolish"),
            "law_human_labor_quotas": (_A, "the work is kept for people, against the owners"),
        },
        "law_punishment_focused_criminal_justice": {
            "law_restorative_justice": (_A, "repairing harm, not the state's punishment"),
        },
    },
    # Socialism (era 3)
    "ideology_communist_movement": {"law_unrestricted_automation": dict(_SOCIALIST_AUTOMATION)},
    # the socialist movement's ideology after Reform or Revolution's switch
    # (reform_or_revolution.2), so from Socialism (era 3)
    "ideology_revolutionary_socialist_movement": {
        "law_unrestricted_automation": dict(_SOCIALIST_AUTOMATION),
        "law_traditional_heredity": {
            "law_corporate_genetic_licensing": (_N, "private corporations' profit, against common ownership"),
        },
    },
    # Political Agitation (era 4). Traditional Heredity keeps its stance: State
    # Eugenics opens in era 5, within the grace.
    "ideology_fascist_movement": {
        "law_unrestricted_automation": {
            "law_automation_dividend": (_N, "a dividend to everyone is not the corporatist state's order"),
        },
        "law_no_ministry_of_propaganda": {},
    },
    # Egalitarianism (era 2)
    "ideology_radical_movement": {
        "law_unrestricted_automation": {
            "law_human_labor_quotas": (_N, "it bars owners from their machines, not a liberal reform"),
        },
        "law_punishment_focused_criminal_justice": {
            "law_restorative_justice": (_A, "repairing harm, a liberal reform of punishment"),
        },
    },
    # Democracy (era 1), and the liberal movement's republican switch.
    # Unregulated Banking keeps its stance: Free Mutual Banking and Universal
    # Banking open in era 2, within the grace.
    "ideology_liberal_movement": {"law_punishment_focused_criminal_justice": {
        "law_restorative_justice": (_A, "repairing harm, a liberal reform of punishment"),
    }},
    "ideology_liberal_republican_movement": {"law_punishment_focused_criminal_justice": {
        "law_restorative_justice": (_A, "repairing harm, a liberal reform of punishment"),
    }},
    # the German, Italian, Yugoslav and Dominican national movements: no
    # technology, so from 1836
    "ideology_national_liberal_movement": {"law_punishment_focused_criminal_justice": {
        "law_rehabilitation_focused_criminal_justice": (_A, "reintegrating offenders, a liberal reform"),
    }},
    # the religious majority movement: no technology, so from 1836
    "ideology_traditionalist_movement": {"law_no_ministry_of_religion": {}},
    # the cultural minority movement whose culture shares nothing with the
    # primary ones: no technology, so from 1836
    "ideology_pluralist_movement_4": {"law_no_ministry_of_refugee_affairs": {}},
    # no technology, so from 1836
    "ideology_reactionary_movement": {"law_no_ministry_of_intelligence_and_security": {}},
}
# {(ideology, law): the lawgroup's stances before the change}, for the test.
LOCKED_DEFAULT_SOURCES = {}
for _ideology, _laws in NEUTRAL_ON_LOCKED_DEFAULT.items():
    for _law, _choices in _laws.items():
        _group = LOCKED_DEFAULT_GROUPS[_law]
        LOCKED_DEFAULT_SOURCES[(_ideology, _law)] = list(modifications[_ideology][_group])
        modifications[_ideology][_group] = neutral_on_locked_default(modifications[_ideology][_group], _law, _choices)

# Vanilla 1.15 gave two interest groups a successor ideology: the Armed Forces
# hold Militarist where they held Patriotic (the Petty Bourgeoisie keep
# Patriotic), and Russia's Landowners trade Patriarchal for Domostroy
# (ideology_russian_patriarchal). Each successor takes a copy of the stances
# the mod gives the ideology it replaces, so those groups keep them.
for _successor, _source in (
    ("ideology_militarist", "ideology_patriotic"),
    ("ideology_russian_patriarchal", "ideology_patriarchal"),
):
    assert _successor not in modifications, _successor
    modifications[_successor] = {group: list(lines) for group, lines in modifications[_source].items()}

# The Armed Forces had no view on citizenship until serving could earn it (#627). Theirs alone: Patriotic keeps none.
assert "lawgroup_citizenship" not in modifications["ideology_militarist"]
modifications["ideology_militarist"]["lawgroup_citizenship"] = _CITIZENSHIP_NEUTRAL + [
    ("law_confessional_citizenship", "neutral"), ("law_service_citizenship", "strongly_approve"),
    ("law_proprietary_citizenship", "neutral")]
