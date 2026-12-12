<h2 id="intuition">Let an observation belong to two explanations</h2>

Four toy calibration offsets are −3, −2, 2 and 3. One bell curve centered at zero spreads probability across the gap. Two bell curves can put more density near the observations. A reading near zero may still be compatible with either component; forcing a hard assignment discards that uncertainty.

A Gaussian mixture model first picks a hidden component, then draws an observation from that component's Gaussian distribution. It is a density model. Component memberships can also be used for clustering, but a component is not automatically a physical operating mode or a verified class.

We will fit two means and their mixing weights while holding the common variance fixed at one. Starting from means −1 and 1 moves them near −2.499908 and 2.499908 after five EM rounds, whereas starting both means at zero leaves them stuck there with a much lower training likelihood. The same objective can lead to different results because initialization matters.
