# Ranwar L5 Godot preview benchmark

**28 November 2026, 10:06 IST.** The revised day GLB loaded and rendered in Godot. Windows peak working set passed the 2 GB limit at **740,483,072 bytes (706.2 MiB)**. Three of four views exceeded the **33.3 ms p95** frame-time limit, so D24 remains open. [Frame report](run-clean/frames.json) · [Process report](run-clean/process.json)

| View | p50 (ms) | p95 (ms) | p99 (ms) | p95 draw calls | p95 gate |
| --- | ---: | ---: | ---: | ---: | --- |
| [St Peter’s from Hill Road](run-clean/st-peters-hill-road.png) | 36.530 | 50.528 | 73.938 | 1,966 | Fail |
| [St Andrew’s gate](run-clean/st-andrews-gate.png) | 7.809 | 34.985 | 46.543 | 215 | Fail |
| [Vaidya fence gate](run-clean/vaidya-fence-gate.png) | 9.017 | 15.043 | 33.053 | 438 | Pass |
| [Hill Road moving camera](run-clean/hill-road-sweep.png) | 28.894 | 45.622 | 58.174 | 2,470 | Fail |

The benchmark used Godot 4.7.2 Compatibility with OpenGL 3.3 on the Windows 11 Enterprise development laptop (i5-1145G7, Intel Iris Xe driver 32.0.101.7085, 15.7 GiB usable RAM). The viewport and window were both 1280 × 720 at 100% render scale. Low uses the prototype's disabled MSAA setting. The benchmark also disabled screen-space AA, VSync and the frame cap. It used the prototype’s `DistrictDaylight` frozen at 10:30 with its usual sunlight shadows and fog. All four saved captures were opened and inspected. [Engine log](run-clean/godot.log)

The scratch project instantiated the full day GLB through `GLTFDocument` in **7.974 seconds**. Each view warmed up for 60 rendered frames and measured 240 wall-clock intervals between `frame_post_draw` signals. The moving camera traversed about 79 m over its 240 measured frames. There were zero unfocused frames. The launcher sampled the Windows process working-set high-water mark and private memory from process launch through shutdown. [Process samples](run-clean/process-samples.csv)

The measured run fell between the local Blender and Unreal jobs. A shakedown with overlap produced p95 of 61.652 ms at St Peter’s and 70.755 ms on the Hill Road sweep. Treat the isolated run above as the performance baseline. [Shakedown frame report](run-shakedown/frames.json) · [Shakedown process report](run-shakedown/process.json)

The test covers the raw art preview, including the exported L2 LOD1 meshes. The scratch loader does not apply the authored `lod_switch_m` tags, split into streaming tiles or start gameplay systems. Integration measurements still need the tiled loader, its visibility ranges, and normal collision, actors and traffic. The full-scene Blender draw-call proxy is 4,116, with 1,085 of the increase from L3 props. Godot’s per-view draw counts above include the actual work reported for the measured camera and lighting. [Day build stats](../../out/stats-L5.json)

## Reproduce

From the game checkout, give each run a new name.

```powershell
& 'docs\workflows\evidence\hill-road\greybox-map\layers\review\godot-l5\run.ps1' -RunName run-review
```

The launcher uses the pinned Godot executable, reads `../../out/ranwar-L5.glb`, and puts all output in the named evidence directory. For this capture the 96,547,028-byte GLB had SHA-256 `33B95A77C3224C7AF82A9AEA138EBBC44461002E66A15ECEA8A04B6A2B2DD2A2`. [Launcher](run.ps1) · [Camera and sampling script](benchmark.gd) · [Scratch settings](project.godot)
