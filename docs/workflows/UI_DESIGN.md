# UI, maps, and input design

Use the text checklist when shaping and reviewing player-facing Hindi or Marathi. [Hindi and Marathi text](LOCALIZED_TEXT.md)

Name the purpose and entry point for each screen. Keep actions and state visible. Test text length, localization, focus, repeat and hold actions, saved settings, and return behavior with every supported input type.

For a map, record the data source, coordinate projection, zoom choices, bounds, route eligibility and marker ownership. Verify the player, objectives and eligible roads against current gameplay at several positions, including the edge of a newly opened area. A development map can show planned places. Player-facing maps should clearly present the routes the build supports.

## Open-world map views

| View | What to verify |
| --- | --- |
| Whole-world or region map | The playable extent is identifiable and future or restricted areas have clear status. Fit the full playable area from the zoom control and return to the broad view. |
| District map | The current district outline, names, access points and connected links match the runtime route record. |
| Minimap | The local view follows player position and the chosen heading behavior. Clip strokes and markers to the visible extent and keep labels legible as roads and landmarks enter and leave it. |

Use the same world projection for each view. Check an off-screen target, a route-free state, route completion, and a player near the boundary. Apply route emphasis only during the applicable objective or navigation state. Browse the map and resume play while checking that player position and the selected route are preserved.

Review at target resolution, aspect ratio, scaling and contrast settings in the actual game. Check focus, input hints, changing devices and restoration after pause or restart. [Gameplay](GAMEPLAY.md) · [Playtest](PLAYTEST.md)
