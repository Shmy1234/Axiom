# Axiom replay choreography

The signature scene is the population trajectory beside the candidate fits and verdict. Open the completed episode as a static overview, or use Play to see how each experiment changes the evidence. Reset returns to the first recorded observation. The same steps are available from the timeline, Previous step, Next step, and the complete episode log.

| Beat | Trigger and stable frame | Source |
| --- | --- | --- |
| Context | Play from the overview or Reset shows the first experiment, its starting populations, its measurements and the first fit. The decision reads Pending. | Simulated dataset. Observations, experiment settings and posterior weights are recorded in the episode JSON. Curves are reconstructed from this prefix. |
| Transformation | Each playback beat adds one experiment. Its measurement dots brighten, the candidate curves and weights switch to the exact step, and the budget updates. The plot scales stay fixed across the episode. | Simulated dataset. The logged experiment, measurements, spending and posterior are recorded results. Display curves are refits using the existing bounded log-space fitter. |
| Resolution | The last step holds its observation and fit, shows the recorded claim or abstention, and resolves the outcome against the simulation's hidden law. All steps opens the same result as a static overview. | Simulated dataset. The endpoint verdict is recorded in the episode JSON. The dashboard compares it with the generated ground truth. |

The 950 ms beat is presentation time. Simulation time is shown on the horizontal population axes. Only the newest dots fade during playback, from opacity 0.2 to 1 over 220 ms with `cubic-bezier(0.23, 1, 0.32, 1)`. Curves, fit parameters, posteriors and the final verdict update in place at recorded step boundaries. The last step settles immediately. There is no sound.

Play is opt-in for keyboard, pointer and touch. Pause freezes the step and settles the dot highlight. A step, reset, run change, hidden document or out-of-view trajectory stops the clock. The clock stays stopped until Play. Reduced motion shows the static overview and makes the full sequence available one step at a time. Larger dots, textual step and spend status, candidate notes and data tables convey the same evidence without the fade.

The dashboard uses inline SVG, one timer while playing and one viewport observer that disconnects when the timer stops. It has no idle render loop. Curve morphing was rejected because an intermediate geometry would imply a fit with no recorded evidence. A separate cinematic introduction would delay access to replay controls and repeat the same data. The [README captures](../images/) show static frames of the generated dashboard.

The [`axiom.demo` command](../../src/axiom/demo.py) generates the episode records, and the [dashboard adapter](../../src/axiom/dashboard/data.py) reconstructs the displayed curves. The same steps can be recovered from any generated HTML file with those records embedded.
