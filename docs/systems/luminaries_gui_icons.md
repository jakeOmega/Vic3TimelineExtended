# Luminaries and World Events GUI icons

The Nation tab's Luminaries section, the World window (`gui/te_luminaries.gui`) and the World Events window (`gui/te_world_events.gui`) draw these icons, and two top-bar alerts (`common/alert_types/te_system_alerts.txt`) use two more. They borrowed Cultural Hegemony's specialty icons and the UN's peacekeepers until the render of 2026-12-22 (the pioneers until the one after it). All are 150 px, in `gfx/interface/icons/luminaries_icons/`, and show at 24 to 44 px.

**Remaking one.** They come from the icon pipeline: the `lum` category in `scripts/image_pipeline/icon_prompts.py`. Change the entry, re-render, review and write; the path stays the same.

| Icon | Shows | Where | File |
|---|---|---|---|
| Scientist | a brass telescope | the Scientists cell, cards and rows, a science prize in the calendar and the record | `gfx/interface/icons/luminaries_icons/scientist.dds` |
| Artist | paintbrushes in a clay jar | the Artists cell, cards and rows, an art prize in the calendar and the record | `gfx/interface/icons/luminaries_icons/artist.dds` |
| World | a globe with a gold laurel | the cell for luminaries worldwide | `gfx/interface/icons/luminaries_icons/world.dds` |
| Next | a gold star in a jewel box | the Next Luminary cell | `gfx/interface/icons/luminaries_icons/next.dds` |
| Leaving | a suitcase with a rolled blueprint | the alert for a luminary about to leave | `gfx/interface/icons/luminaries_icons/leaving.dds` |
| Olympic Games | a torch and an olive branch | the Games' card, calendar and record | `gfx/interface/icons/luminaries_icons/games.dds` |
| World's Fair | a round pavilion with a green copper dome | the Fair's card, calendar and record | `gfx/interface/icons/luminaries_icons/fair.dds` |
| World Cup | a gold trophy and a leather ball | the Cup's card, calendar and record | `gfx/interface/icons/luminaries_icons/cup.dds` |
| World Prize | a gold medal on a ribbon | the prize's card | `gfx/interface/icons/luminaries_icons/prize.dds` |
| Peace | a dove and an olive branch | a peace prize in the calendar and the record | `gfx/interface/icons/luminaries_icons/peace.dds` |
| Bids open | a sealed envelope and a trophy | the alert for open bids | `gfx/interface/icons/luminaries_icons/bids_open.dds` |
| Explorer | a tan hat on a coil of rope | an explorer's row and card, the pioneer role and the Pioneers cell | `gfx/interface/icons/luminaries_icons/explorer.dds` |
| Aviator | a leather flying cap with brass goggles | an aviator's row and card | `gfx/interface/icons/luminaries_icons/aviator.dds` |
| Astronaut | a white space helmet with an orange collar | an astronaut's row and card | `gfx/interface/icons/luminaries_icons/astronaut.dds` |

**Stars** draw the matching specialty icon of Cultural Hegemony (`ch_icons/specialty_cinema.dds`, `specialty_music.dds`, `specialty_sport.dds`), and the Stars cell and the role the cinema one.

