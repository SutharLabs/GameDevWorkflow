# Gameplay and systems

Define the player's entry point, expected inputs, valid states, primary outcome, exit, recovery, and effects on existing progression. Preserve stable state and data formats whenever the feature can resume from old saves.

- Movement and vehicles need body contacts, steering and camera, obstruction behavior, interruptions, and retained controls. Recheck safe entry and exit.
- Interactions and missions need clear gates, a single owner of events and rewards, cancelled or repeated input tests, and checkpoint or reload checks.
- NPC and traffic behavior needs route ownership, legal access, yield or blockage behavior, spawn validity, and recovery.
- HUD, audio, animation and VFX respond to the actual state or event. Verify readable feedback and cleanup on cancellation, respawn and repeat.

## Open-world routes and residency

- Exercise the new and adjacent legal links in the intended directions. Use the relevant traversal modes, including a slow walk through thresholds and the largest supported vehicle at the tightest turn. Run a controlled repeatable pass, then a normal pass with live traffic or NPCs.
- Cross any streaming boundary from both sides. Revisit after unload and re-entry, change movement speed where supported, and check the ground, blocking volumes, prompts, actors, and objective state. Test returning from a save if the area can be loaded from one.
- Verify an intended boundary with its normal sign, access restriction, or turn-back space. Exercise actual fall or stuck recovery as a separate test. Record which position, player state, and mission progress each action preserves.

Test with ordinary inputs from a known state, then cover edge cases through the normal entry point. Recheck adjacent behavior likely to share the state or collision path. [Native integration](NATIVE_GAMEPLAY_REVIEW.md) · [Playtest](PLAYTEST.md)
