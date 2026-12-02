# Area role prompts

Give each role the shared frame, source references, worktree and revision, named files, scope, and expected evidence. Use [agent ownership](../../AGENT_WORKFLOW.md) for the task contract. Keep the output directories disjoint.

| Role | Prompt |
| --- | --- |
| Reference scout | Collect dated and attributed map, aerial and street inputs. Register the evidence together using stable anchors and record estimated or obscured features. |
| World layout | Build the measured blockout, register entrances and paths, test collision and clearance, and populate the greybox lock evidence. |
| Ground and façades | Add the named approved layer within the measured layout. Review seams, steps, width, roof silhouette and storefront access. Capture the same camera views as the baseline. |
| Props, lighting and performance | Place the assigned layer with route and gate clearance. Review actual rendering and costs at target player distance and preset. |
| Gameplay | Verify normal walk and drive access, anchor interaction, route limits, map projection and restoration. |
| QA review | Compare baseline and candidate in isolated and playable environments. Log defects and pending checks with reproducible evidence. |

Return the changed paths, source references and hashes where applicable, verification commands, results and a single next check for each unresolved issue. [Area recreation](../AREA_RECREATION.md)
