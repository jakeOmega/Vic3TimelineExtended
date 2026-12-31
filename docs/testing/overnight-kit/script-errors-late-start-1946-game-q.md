# Script system errors: late start 1946, game Q

**Total: 3568 "Script system error" entries of 45 kinds.**

Expected about 3,568 entries of 45 kinds, 3,270 of them about `five_year_plan_drafting_var` in `common/journal_entries/00_communism.txt`. Found 3,568 entries of 45 kinds. 3,270 are at `00_communism.txt:1165`; 1,090 of those name `five_year_plan_drafting_var`, and the rest are the errors that the same line logs along with it (an unset scope and an invalid comparison). The entry total matches; the number of kinds matches; the communism count matches.

Source: `error.log` and `error.1.log` to `error.3.log` of the 1946 start's game Q, final copy (error.3.log: 0, error.2.log: 0, error.1.log: 2130, error.log: 1438). The files hold one session, from 00:56 to 02:47 local time on 2026-12-31. No rotated file older than `error.3.log` exists in the folder.

A kind is one error message at one script location (the first line after "Script location:"); ids, dates and numbers in the message are ignored. The lines after the first location are the calling scripts; where one kind was reached by more than one chain of callers, that is noted. Each example is the first entry of its kind, as it stands in the log.

## 1. 1090 times: `common/journal_entries/00_communism.txt:1165`

```text
[00:59:03][jomini_script_system.cpp:247]: Script system error!
  Error: Failed to fetch variable for 'five_year_plan_drafting_var' due to not being set
  Script location: common/journal_entries/00_communism.txt:1165
```

## 2. 1090 times: `common/journal_entries/00_communism.txt:1165`

```text
[00:59:03][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'var' returned an unset scope
  Script location: common/journal_entries/00_communism.txt:1165
```

## 3. 1090 times: `common/journal_entries/00_communism.txt:1165`

```text
[00:59:03][jomini_script_system.cpp:247]: Script system error!
  Error: Invalid left side during comparison 'var'
  Script location: common/journal_entries/00_communism.txt:1165
```

## 4. 112 times: `common/scripted_triggers/00_ai_triggers.txt:165`

Reached by 2 different chains of callers.

```text
[01:04:23][jomini_script_system.cpp:247]: Script system error!
  Error: Left side and right side during comparison were of different types (left was 'law', right was 'law_type')
  Script location: common/scripted_triggers/00_ai_triggers.txt:165
common/ai_strategies/03_political_strategies.txt:269
```

## 5. 35 times: `common/ideologies/modified.txt:4092`

Reached by 4 different chains of callers.

```text
[00:59:13][jomini_script_system.cpp:247]: Script system error!
  Error: is_in_government trigger [ Wrong scope for trigger: character, expected interest_group ]
  Script location: common/ideologies/modified.txt:4092
```

## 6. 34 times: `common/on_actions/00_code_on_actions.txt:1833`

```text
[01:08:09][jomini_script_system.cpp:247]: Script system error!
  Error: untyped effect [ Scoped object is not valid. Type: Diplo action  (4294967295) ]
  Script location: common/on_actions/00_code_on_actions.txt:1833
events/covert_warfare_events.txt:682
```

## 7. 24 times: `<unknown>:0`

```text
[01:00:58][jomini_script_system.cpp:247]: Script system error!
  Error: untyped trigger [ Scoped object of type 'country' is not valid (Country  (4294967295)) ]
  Script location: <unknown>:0
```

## 8. 12 times: `common/laws/00_distribution_of_power.txt:1321`

```text
[00:57:27][jomini_script_system.cpp:247]: Script system error!
  Error: set_only_legal_party_from_ig effect [ Invalid target interestgroup ]
  Script location: common/laws/00_distribution_of_power.txt:1321
```

## 9. 12 times: `events/agitators_events/agitators_law_events.txt:274`

```text
[01:07:23][jomini_script_system.cpp:247]: Script system error!
  Error: has_law_or_variant trigger [ Given law is a variant, we expect the parent ]
  Script location: events/agitators_events/agitators_law_events.txt:274
```

## 10. 8 times: `common/scripted_effects/00_scripted_effects.txt:17`

Reached by 2 different chains of callers.

```text
[01:18:53][jomini_script_system.cpp:247]: Script system error!
  Error: remove_character_role effect [ Attempting to remove role that character does not have ]
  Script location: common/scripted_effects/00_scripted_effects.txt:17
events/royal_wedding.txt:178
```

## 11. 8 times: `common/scripted_effects/00_scripted_effects.txt:18`

Reached by 2 different chains of callers.

```text
[01:18:53][jomini_script_system.cpp:247]: Script system error!
  Error: remove_character_role effect [ Attempting to remove role that character does not have ]
  Script location: common/scripted_effects/00_scripted_effects.txt:18
events/royal_wedding.txt:178
```

## 12. 6 times: `common/scripted_triggers/00_ai_triggers.txt:1351`

Reached by 3 different chains of callers.

```text
[01:20:36][jomini_script_system.cpp:247]: Script system error!
  Error: has_journal_entry trigger [ Wrong scope for trigger: character, expected country ]
  Script location: common/scripted_triggers/00_ai_triggers.txt:1351
events/india_events/jail.txt:59
```

## 13. 3 times: `gfx/map/spline_network/military_route_graphics/02_railroad_vehicles.txt:7`

```text
[01:19:58][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'market' returned an invalid object
  Script location: gfx/map/spline_network/military_route_graphics/02_railroad_vehicles.txt:7
```

## 14. 3 times: `gfx/map/spline_network/military_route_graphics/02_railroad_vehicles.txt:16`

```text
[01:19:58][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'market' returned an invalid object
  Script location: gfx/map/spline_network/military_route_graphics/02_railroad_vehicles.txt:16
```

## 15. 3 times: `common/company_charter_types/00_company_charter_types.txt:130`

```text
[01:47:22][jomini_script_system.cpp:247]: Script system error!
  Error: untyped trigger [ Scoped object of type 'company' is not valid (Company (4294967295)) ]
  Script location: common/company_charter_types/00_company_charter_types.txt:130
```

## 16. 2 times: `events/agitators_events/agitators_law_events.txt:1021`

```text
[01:13:55][jomini_script_system.cpp:247]: Script system error!
  Error: Undefined event target 'supporting_ig'
  Script location: events/agitators_events/agitators_law_events.txt:1021
```

## 17. 2 times: `events/agitators_events/agitators_law_events.txt:1021`

```text
[01:13:55][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'scope' returned an unset scope
  Script location: events/agitators_events/agitators_law_events.txt:1021
```

## 18. 2 times: `events/agitators_events/agitators_law_events.txt:1022`

```text
[01:13:55][jomini_script_system.cpp:247]: Script system error!
  Error: add_modifier effect [ Wrong scope for effect: none, expected country, building, character, institution, interest_group, journal_entry, political_movement, power_bloc, state ]
  Script location: events/agitators_events/agitators_law_events.txt:1022
```

## 19. 2 times: `common/scripted_triggers/00_ai_triggers.txt:1342`

```text
[01:20:36][jomini_script_system.cpp:247]: Script system error!
  Error: has_journal_entry trigger [ Wrong scope for trigger: character, expected country ]
  Script location: common/scripted_triggers/00_ai_triggers.txt:1342
events/india_events/jail.txt:214
```

## 20. 2 times: `common/company_charter_types/00_company_charter_types.txt:80`

```text
[01:47:22][jomini_script_system.cpp:247]: Script system error!
  Error: untyped trigger [ Scoped object of type 'company' is not valid (Company (4294967295)) ]
  Script location: common/company_charter_types/00_company_charter_types.txt:80
```

## 21. 2 times: `events/agitators_events/agitators_law_events.txt:1037`

```text
[01:55:35][jomini_script_system.cpp:247]: Script system error!
  Error: Undefined event target 'supporting_ig'
  Script location: events/agitators_events/agitators_law_events.txt:1037
```

## 22. 2 times: `events/agitators_events/agitators_law_events.txt:1037`

```text
[01:55:35][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'scope' returned an unset scope
  Script location: events/agitators_events/agitators_law_events.txt:1037
```

## 23. 2 times: `events/agitators_events/agitators_law_events.txt:1038`

```text
[01:55:35][jomini_script_system.cpp:247]: Script system error!
  Error: add_modifier effect [ Wrong scope for effect: none, expected country, building, character, institution, interest_group, journal_entry, political_movement, power_bloc, state ]
  Script location: events/agitators_events/agitators_law_events.txt:1038
```

## 24. 1 time: `common/scripted_effects/00_dynamic_state_names_africa.txt:309`

```text
[00:57:26][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'state' returned an invalid object
  Script location: common/scripted_effects/00_dynamic_state_names_africa.txt:309
common/on_actions/00_code_on_actions.txt:4207
common/scripted_effects/00_dynamic_state_names.txt:11
common/scripted_effects/00_dynamic_state_names.txt:236
common/scripted_effects/00_dynamic_state_names_africa.txt:58
```

## 25. 1 time: `common/scripted_effects/00_dynamic_state_names_africa.txt:309`

```text
[00:57:26][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'owner' returned an invalid object
  Script location: common/scripted_effects/00_dynamic_state_names_africa.txt:309
common/on_actions/00_code_on_actions.txt:4207
common/scripted_effects/00_dynamic_state_names.txt:11
common/scripted_effects/00_dynamic_state_names.txt:236
common/scripted_effects/00_dynamic_state_names_africa.txt:58
```

## 26. 1 time: `common/scripted_effects/00_dynamic_state_names_africa.txt:349`

```text
[00:57:26][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'state' returned an invalid object
  Script location: common/scripted_effects/00_dynamic_state_names_africa.txt:349
common/on_actions/00_code_on_actions.txt:4207
common/scripted_effects/00_dynamic_state_names.txt:11
common/scripted_effects/00_dynamic_state_names.txt:236
common/scripted_effects/00_dynamic_state_names_africa.txt:58
```

## 27. 1 time: `common/scripted_effects/00_dynamic_state_names_africa.txt:349`

```text
[00:57:26][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'owner' returned an invalid object
  Script location: common/scripted_effects/00_dynamic_state_names_africa.txt:349
common/on_actions/00_code_on_actions.txt:4207
common/scripted_effects/00_dynamic_state_names.txt:11
common/scripted_effects/00_dynamic_state_names.txt:236
common/scripted_effects/00_dynamic_state_names_africa.txt:58
```

## 28. 1 time: `common/scripted_effects/00_victoria_scripted_effects.txt:2372`

```text
[00:57:26][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'ruler' returned an invalid object
  Script location: common/scripted_effects/00_victoria_scripted_effects.txt:2372
common/laws/00_governance_principles.txt:131
```

## 29. 1 time: `common/scripted_effects/00_victoria_scripted_effects.txt:2414`

```text
[00:57:26][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'ruler' returned an invalid object
  Script location: common/scripted_effects/00_victoria_scripted_effects.txt:2414
common/laws/00_governance_principles.txt:131
```

## 30. 1 time: `common/scripted_effects/00_victoria_scripted_effects.txt:2456`

```text
[00:57:26][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'ruler' returned an invalid object
  Script location: common/scripted_effects/00_victoria_scripted_effects.txt:2456
common/laws/00_governance_principles.txt:131
```

## 31. 1 time: `common/scripted_effects/00_lobby_effects.txt:149`

```text
[01:01:58][jomini_script_system.cpp:247]: Script system error!
  Error: change_appeasement effect [ Appeasement change failed, check that 'appeasement_special_events_negative' is a valid appeasement reason for political lobby 'lobby_pro_overlord' ]
  Script location: common/scripted_effects/00_lobby_effects.txt:149
common/on_actions/un_on_actions.txt:128
common/scripted_effects/un_vote_effects.txt:592
events/un_vote_events.txt:2904
common/diplomatic_catalysts/00_diplomatic_catalysts.txt:2413
```

## 32. 1 time: `common/company_charter_types/00_company_charter_types.txt:8`

```text
[01:47:22][jomini_script_system.cpp:247]: Script system error!
  Error: untyped trigger [ Scoped object of type 'company' is not valid (Company (4294967295)) ]
  Script location: common/company_charter_types/00_company_charter_types.txt:8
```

## 33. 1 time: `common/company_charter_types/00_company_charter_types.txt:187`

```text
[01:47:22][jomini_script_system.cpp:247]: Script system error!
  Error: untyped trigger [ Scoped object of type 'company' is not valid (Company (4294967295)) ]
  Script location: common/company_charter_types/00_company_charter_types.txt:187
```

## 34. 1 time: `events/agitators_events/agitator_law_events_2.txt:3543`

```text
[01:57:52][jomini_script_system.cpp:247]: Script system error!
  Error: Undefined event target 'govnas'
  Script location: events/agitators_events/agitator_law_events_2.txt:3543
```

## 35. 1 time: `events/agitators_events/agitator_law_events_2.txt:3543`

```text
[01:57:52][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'scope' returned an unset scope
  Script location: events/agitators_events/agitator_law_events_2.txt:3543
```

## 36. 1 time: `events/agitators_events/agitator_law_events_2.txt:3544`

```text
[01:57:52][jomini_script_system.cpp:247]: Script system error!
  Error: add_modifier effect [ Wrong scope for effect: none, expected country, building, character, institution, interest_group, journal_entry, political_movement, power_bloc, state ]
  Script location: events/agitators_events/agitator_law_events_2.txt:3544
```

## 37. 1 time: `events/agitators_events/agitator_law_events_2.txt:417`

```text
[01:58:54][jomini_script_system.cpp:247]: Script system error!
  Error: Undefined event target 'supporting_ig'
  Script location: events/agitators_events/agitator_law_events_2.txt:417
```

## 38. 1 time: `events/agitators_events/agitator_law_events_2.txt:417`

```text
[01:58:54][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'scope' returned an unset scope
  Script location: events/agitators_events/agitator_law_events_2.txt:417
```

## 39. 1 time: `events/agitators_events/agitator_law_events_2.txt:418`

```text
[01:58:54][jomini_script_system.cpp:247]: Script system error!
  Error: add_modifier effect [ Wrong scope for effect: none, expected country, building, character, institution, interest_group, journal_entry, political_movement, power_bloc, state ]
  Script location: events/agitators_events/agitator_law_events_2.txt:418
```

## 40. 1 time: `events/agitators_events/agitator_law_events_2.txt:1291`

```text
[02:05:22][jomini_script_system.cpp:247]: Script system error!
  Error: Undefined event target 'govnas'
  Script location: events/agitators_events/agitator_law_events_2.txt:1291
```

## 41. 1 time: `events/agitators_events/agitator_law_events_2.txt:1291`

```text
[02:05:22][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'scope' returned an unset scope
  Script location: events/agitators_events/agitator_law_events_2.txt:1291
```

## 42. 1 time: `events/agitators_events/agitator_law_events_2.txt:1292`

```text
[02:05:22][jomini_script_system.cpp:247]: Script system error!
  Error: add_modifier effect [ Wrong scope for effect: none, expected country, building, character, institution, interest_group, journal_entry, political_movement, power_bloc, state ]
  Script location: events/agitators_events/agitator_law_events_2.txt:1292
```

## 43. 1 time: `events/agitators_events/agitator_law_events_2.txt:3038`

```text
[02:40:56][jomini_script_system.cpp:247]: Script system error!
  Error: Undefined event target 'govnas'
  Script location: events/agitators_events/agitator_law_events_2.txt:3038
```

## 44. 1 time: `events/agitators_events/agitator_law_events_2.txt:3038`

```text
[02:40:56][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'scope' returned an unset scope
  Script location: events/agitators_events/agitator_law_events_2.txt:3038
```

## 45. 1 time: `events/agitators_events/agitator_law_events_2.txt:3039`

```text
[02:40:56][jomini_script_system.cpp:247]: Script system error!
  Error: leader effect [ Wrong scope for effect: none, expected interest_group ]
  Script location: events/agitators_events/agitator_law_events_2.txt:3039
```
