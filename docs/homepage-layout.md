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
