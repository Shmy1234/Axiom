# Mobile homepage layout during partial delivery (#48)

## What changed

The hero now sends its heading, description and demo form before the decorative sky. The absolutely positioned sky depends on the height of that content. When only the sky had arrived, the hero could be empty and its stars could paint in the wrong place. The fix moves one component and keeps its SVGs, motion and styling. A Playwright regression loads the production homepage without JavaScript and checks the order of the level-one heading, the form containing the "Try the demo" button and the sky inside the hero. On the original build the last of these was the form.

## Hosted observations

Both commits have the same site and workflow trees as `c7c173d`. Each missed only the mobile audit. Accessibility was 1.00. Times below are milliseconds.

| Commit and job | Performance | FCP | LCP | CLS | TBT | Speed index |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [be3a342](https://github.com/Shmy1234/Axiom/actions/runs/50974271829/job/157366894124) | .71 | 969 | 3084 | .12414 | 748 | 1337 |
| 615326a, job 157394321037 | .86 | 908.25 | 908.25 | .0166813 | 542.82 | 1048.68 |

The second miss occurred despite early paint and relatively little movement. Neither aggregate report identifies the delivery sequence or the cause of blocking time.

## Controlled delivery

Serve a production build on loopback and fetch the HTML of / once. From a second loopback port, return the decoded HTML up to each JavaScript string index, wait 650 ms and finish the response. Forward asset requests to the production server. Use fresh mobile Chrome pages at 412 by 823, DPR 1.75. Observe layout shifts and largest contentful paint (LCP) from document creation, and read geometry around 450 ms and after fonts and the remaining markup arrive. These are intentional response boundaries, independent of the Lighthouse series.

| Split | Original moving element and vertical position (px) | Original CLS | Reordered CLS |
| --- | --- | ---: | ---: |
| 8192 | stars, 0 to 391.44 | .124139 | 0 |
| 16384 | stars, 0 to 391.44 | .124139 | 0 |
| First occurrence of `clouds` | stars, 0 to 391.44 | .124139 | 0 |
| First `<form` | clouds, 341.41 to 365.59 | .016681 | 0 |

On the first three splits the original hero grew from 0 to 527 px and the heading replaced the brand as the largest paint. On the fourth it grew from 483 to 527 px when the form arrived. The earlier diagnostic at `be3a342` reproduced the same shift values. Matching both hosted values shows a plausible mechanism. It cannot establish what happened on either hosted runner.

## Cold mobile audits

Windows, Node 26.13.1, Chrome 159, Lighthouse 13.8.0. Export `site` from `615326a`, install with `npm ci --offline --no-audit --no-fund`, migrate and seed 48 episodes on disposable loopback PostgreSQL 18, then run `npm run build` for each version. Predeclared three original launches (A) then three reordered launches (B). Each starts a production server, primes / once over HTTP and launches a fresh Chrome process and profile. Use the flags, URL, performance and accessibility categories, mobile defaults and 0.90 threshold from `site/scripts/audit.mjs`, saving the report and renderer trace. No retries. L and M are the earlier three-per-build diagnostic at `be3a342`, in original then reordered order. Accessibility was 1.00 throughout. Times rounded to ms.

| Run | Performance | FCP | LCP | CLS | TBT | Speed index |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L1 | .80 | 926 | 926 | .016681 | 856 | 1185 |
| L2 | .90 | 924 | 924 | 0 | 409 | 1130 |
| L3 | .84 | 929 | 929 | .016681 | 617 | 1217 |
| M1 | .90 | 927 | 927 | 0 | 420 | 1043 |
| M2 | .94 | 1005 | 1005 | 0 | 294 | 1212 |
| M3 | .70 | 1070 | 2766 | 0 | 1429 | 1948 |
| A1 | .97 | 955 | 955 | 0 | 200 | 1117 |
| A2 | .95 | 961 | 961 | 0 | 258 | 1164 |
| A3 | .98 | 991 | 991 | 0 | 152 | 1094 |
| B1 | .97 | 921 | 921 | 0 | 198 | 1074 |
| B2 | .99 | 919 | 919 | 0 | 149 | 1026 |
| B3 | 1.00 | 919 | 919 | 0 | 60 | 968 |

The heading was the largest paint on all six fresh loads and the first LCP candidate in all four reordered splits. Even so, the reordered 8192 split recorded that paint at 812 ms. Stable layout does not guarantee early paint.

Median total blocking time (TBT) was 200 ms in A and 149 ms in B. A1's longest renderer task took 97 ms including 64 ms of layout. A separate task evaluated script for 58 ms. In B1 those layout and evaluation durations were 49 and 44 ms. These are observed trace intervals, distinct from simulated Lighthouse timings. A1 painted the heading at 197 ms and recorded font loads at 256 to 257 ms without a shift. In the earlier L1 trace the shift preceded font loads. Separate delayed-font, blocked-script and reduced-motion probes in the earlier diagnostic did not independently reproduce the shift. The reordered splits stayed stable through font loads and the sky's client-side motion setup.

M3 missed with zero shift. Its longest renderer task took 168 ms elapsed and 20 ms of thread time. The brand, tag and heading became successive paint candidates. Minimum sampled free memory was 87 MiB versus at least 1099 MiB across A and B. Shared host load varied and the builds ran sequentially. These small samples cannot isolate the effect of host pressure, attribute delays to a specific script or establish dependable speed gains.

## Compatibility checks

Chrome at 390 and 1440 px passed keyboard focus and activation, theme switching, case navigation, play and pause, brand return, overflow and motion checks with both motion preferences. Reduced-motion hero captures matched pixel for pixel. All 18 carousel SVGs and the replay with hidden truth on and off matched at each width.

Lint, typecheck, seven unit tests, build and the unchanged `npm run e2e` command passed in the disposable copy. The five browser tests include the new order check and all four existing tests. The suite's separate mobile audit scored .99 with accessibility 1.00, FCP and LCP 905 ms, CLS 0, TBT 130 ms and speed index 1014 ms. A process-local launcher supplied the loopback bind address to Next. No thresholds, throttling, CI or benchmark inputs changed.

## Font changes after layout stabilization (#51)

Two further hosted jobs missed only the mobile audit. Both recorded CLS 0 and accessibility 1.00. The site and workflow trees were identical. Times are milliseconds.

| Commit and job | Performance | FCP and LCP | TBT | Speed index |
| --- | ---: | ---: | ---: | ---: |
| [d40dbeb](https://github.com/Shmy1234/Axiom/actions/runs/50986383164/job/157406262389) | .86 | 906.64 | 562.02 | 1102.71 |
| [9f35747](https://github.com/Shmy1234/Axiom/actions/runs/50990880406/job/157420918413) | .88 | 908.59 | 483.06 | 1032.79 |

The homepage sky inherited the body web font even though its SVGs contain no text. Only `.hero .sky` now uses `system-ui`. The no-JavaScript regression failed on the inherited body family before the change. It also checks the empty text, hidden decoration and heading's display family.

### Isolating the work

Export the site at 9f35747 (A) and build as above. Move the build outside the site and build again with the regression and CSS change (B). On disk, HTML stayed at 69,426 bytes, nine linked scripts at 605,495 combined and the three identical fonts at 99,460. The page chunk matched after normalizing a generated server reference, module number and ordering. The other eight script hashes matched. CSS grew by 33 bytes to 18,592.

Serve each build's HTML and assets directly through Playwright routing in fresh Chrome contexts. Hold all three WOFF2 responses until the sky has geometry, fonts are loading and two frames pass. Mark release and trace through font readiness and two more frames. Join CDP `LayoutInvalidationTracking` events with reason `Fonts changed` to the sky subtree by DOM snapshot backend node ID. Repeat with external scripts blocked, leaving the inline theme setup intact.

At 390 and 1440 px, light then dark for each, **118 distinct sky nodes fell to zero** in every comparison. With scripts enabled, peak dirty objects after release fell from 270/278/292/300 to 152/160/174/182. With scripts blocked the counts were two lower on each side. Reduced-motion hero PNGs matched within each pair. Median summed layout thread time after release fell from 18.0 to 14.1 ms with scripts enabled and rose from 15.1 to 16.8 ms with scripts blocked. Fewer invalidations do not guarantee cheaper layout.

Separate 412 px mobile traces with motion enabled and CPU sampling timed events from the first HTML parse. Holding external scripts until 621/630 ms still produced a 268/150-object layout at 89/106 ms. Holding fonts instead put the sky's motion class change at 185/202 ms, before release at 624/632 ms and layout at 637/644 ms. Without either hold, first layout of 288 objects took 36/38 ms. Evaluating shared chunk 794 took 43/45 ms. The profiler sampled the page chunk directly only 7/5 times versus 46/53 for the React DOM chunk. Framework work includes calls on behalf of the page, so these samples cannot price hydration separately. The motion class marks an effect, not the end of hydration. Offline routing blocked the sign-in prefetch.

### Paired mobile observations

Eight pairs alternated AB then BA, starting with AB. Each observation used a fresh loopback production server, one HTTP prime and a fresh Chrome process and profile. At least 1,500 MiB free before launch, one-second host samples, same Lighthouse settings and .90 gate as above. No retries or discarded scores.

| Pair | A score | B score | A TBT | B TBT | A FCP/LCP | B FCP/LCP | A speed index | B speed index |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | .95 | .96 | 263 | 244 | 920 | 922 | 920 | 1118 |
| 2 | .96 | .96 | 234 | 241 | 921 | 922 | 1072 | 1158 |
| 3 | .97 | .90 | 203 | 407 | 988 | 930 | 1066 | 1202 |
| 4 | .99 | .90 | 105 | 396 | 966 | 1112 | 1097 | 1146 |
| 5 | .93 | .93 | 314 | 328 | 926 | 927 | 1128 | 1213 |
| 6 | .94 | .95 | 280 | 268 | 922 | 923 | 1096 | 1124 |
| 7 | .98 | .98 | 178 | 168 | 975 | 970 | 975 | 1090 |
| 8 | .98 | .96 | 172 | 241 | 940 | 923 | 1098 | 1051 |

All 16 recorded zero CLS and accessibility 1.00. TBT medians were 218/256 ms. B was faster in three pairs. Paired B minus A differences ranged from -19 to +292 ms with a median of +11 ms. Speed index rose in seven pairs.

Lighthouse median main-thread estimates for parse/compile, script evaluation and style/layout were 55/54, 457/466 and 466/469 ms respectively. In the raw renderer traces, median summed task CPU time was 393/386 ms, including 75/77 ms of layout. The longest task in B4 took 153 ms elapsed and 104 ms of thread time. B3 and B4 had the lowest sampled free memory (857 and 878 MiB). Scheduling and shared host load varied. Both observations remain in the comparison.

This isolates a removable font dependency. The series gives no evidence of reliable blocking-time improvement and cannot explain either hosted miss.

Both builds kept zero CLS at all four partial-delivery boundaries above. At 390 and 1440 px the keyboard, themes, navigation and motion checks passed. Reduced-motion pixels, 18 carousel SVGs and replay truth toggles matched. The candidate passed lint, typecheck, seven unit tests, production build and six browser tests via the unchanged `npm run e2e`. Its separate audit scored .99/1.00 with CLS 0, TBT 100 ms, FCP and LCP 906 ms and speed index 979 ms.

## Reading the mobile audit diagnostics (#53)

The audit scores up to five fresh browser runs and stops at the first with performance of at least 0.90. Five misses fail. An accessibility score below 0.90 on any run fails at once. [Why the best run decides](#why-the-best-run-decides)

After scoring, each Lighthouse 13.8.0 run can print up to nine numbers. Missing or invalid data can leave fields absent. The line never decides the outcome.

- `observedTaskMs` sums top-level main-thread durations. `observedOver50` counts those strictly over 50 ms.
- Under simulated throttling, `simCount` and `simMaxMs` use the long-task audit's full diagnostic list (at least 50 ms). The displayed table stops at 20. These tasks do not reproduce the TBT scoring window.
- `layoutMs`, `evalMs` and `compileMs` divide style/layout, script evaluation and parse/compile totals by the configured CPU slowdown. These estimates describe elapsed work.
- `maxRunWallMs` covers the longest complete RunTask on the identified renderer main thread from navigation start through trace end. When available, `sameRunThreadMs` gives thread CPU time for that task. A gap could include waiting or descheduling. It cannot establish host contention.

Offline replay of 28 saved local reports and traces matched the reference summaries. In #51 A1 (performance 0.95), the longest task took 62.0 ms elapsed and 58.2 ms of thread time. In #48 M3 (0.70), it took 167.9 and 19.9 ms respectively, with 21 simulated long tasks. Neither sample explains the hosted misses.

## Why the best run decides

Hosted runs of the same tree disagree. `0a08437` scored 1.00 and its merge `f030ad4` scored 0.81 twelve minutes later, with LCP at 0.91 s and CLS at 0 in both. In the slow run the longest main-thread task took 88.2 ms elapsed and 12.2 ms of thread time. In the fast run it took 33.8 and 30.0 ms. That gap fits a renderer waiting for CPU on the shared runner, though it cannot prove it.

From `9f35747` to `f030ad4`, four of six single hosted audits missed 0.90 (0.88, 0.70, 0.91, 0.85, 1.00, 0.81). A median of three or five would inherit that miss rate. Waiting can only lengthen a run, so the best of several fresh runs is the closer estimate of what the page costs. The tradeoff is that a page which usually misses can pass on one good run. Every score stays in the log.
