# GameDevWorkflow

Shared development guides, agent roles, and small tools for building and verifying games. Start in a game checkout with its own instructions, engine versions, and acceptance criteria. Use this repository for practices you want to carry across projects.

## Use in a game project

1. Read the game's instructions, then use the [workflow index](docs/workflows/README.md) to choose the guide for the task.
2. Record the workflow repository URL and full commit SHA in the game's development setup or handoff. Update that pin after reviewing and testing a newer revision. Tools run from a separate workflow checkout.
3. Keep the game's paths, engine pins, performance budgets, asset rights, releases, and test results in the game repository. The game owns its build and launch commands.

## Scaffold a playable area

Run the standard-library Python tool from this checkout. Use an existing game directory and a lowercase slug.

```text
python docs/workflows/area-recreation/tools/new_area.py --project-root /path/to/game --area harbor-market --dry-run
python docs/workflows/area-recreation/tools/new_area.py --project-root /path/to/game --area harbor-market
```

This creates `docs/areas/harbor-market/AREA.md` and folders for references, layout evidence, and playtests. The [area recreation guide](docs/workflows/AREA_RECREATION.md) explains what to record. The [greybox lock](docs/workflows/GREYBOX_LOCK.md) covers the review before detailed art.

## Improve the workflow

Record a repeatable lesson in the guide that owns it. Use a small example that works outside the originating game and link its evidence. Review guide links, Python syntax, and the scaffold dry run before recommending a new pin to a game project. [Agent ownership](docs/AGENT_WORKFLOW.md) · [Build and package verification](docs/BUILD_WORKFLOW.md)
