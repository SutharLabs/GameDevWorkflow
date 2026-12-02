# Gameplay and systems

Define the player's entry point, expected inputs, valid states, primary outcome, exit, recovery, and effects on existing progression. Preserve stable state and data formats whenever the feature can resume from old saves.

- Movement and vehicles need body contacts, steering and camera, obstruction behavior, interruptions, and retained controls. Recheck safe entry and exit.
- Interactions and missions need clear gates, a single owner of events and rewards, cancelled or repeated input tests, and checkpoint or reload checks.
- NPC and traffic behavior needs route ownership, legal access, yield or blockage behavior, spawn validity, and recovery.
- HUD, audio, animation and VFX respond to the actual state or event. Verify readable feedback and cleanup on cancellation, respawn and repeat.

Test with ordinary inputs from a known state, then cover edge cases through the normal entry point. Recheck adjacent behavior likely to share the state or collision path. [Native integration](NATIVE_GAMEPLAY_REVIEW.md) · [Playtest](PLAYTEST.md)
