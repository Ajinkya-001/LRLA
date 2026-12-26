# Flight results · Marsouins

[Overview](../README.md) · [Method and limitations](../docs/method.md)

Three recorded software-in-the-loop flights used an external reference map. The table covers the interval between first and last retained observations. Run 25 stops before the farm endpoint. The data document separate trials with different coverage. They cannot rank algorithms.

| Run | Scored samples | Simulated span | Horizontal median / p95 / max (m) | 3D median / p95 / max (m) |
| --- | ---: | ---: | --- | --- |
| 24 · headless | 1,140 | 319.35 s | 2.047 / 2.484 / 2.817 | 2.118 / 2.547 / 2.872 |
| 25 · partial | 915 | 233.90 s | 0.941 / 1.351 / 1.552 | 1.047 / 1.435 / 1.633 |
| 26 · presentation | 1,085 | 261.07 s | 1.031 / 1.716 / 1.895 | 1.139 / 1.780 / 1.979 |

![Time histories and empirical cumulative distribution](comparison.png)

**Map availability matters.** Runs 24 and 25 contain sampled coarse position-fix diagnostics. Run 26 has no positive visual fix in its sampled status field. The logger can repeat a status or miss a brief event. These data cannot establish an accepted fix count or attribute run 26’s lower error to visual TRN.

## Run 24 in detail

![Gazebo and estimated ground tracks in local coordinates](track.png)

The two tracks overlap at kilometre scale. The estimated series uses the latest available position at logging time, and the Gazebo series is translated to the configured start. The following errors come from time-matched messages.

![Signed drift by axis, spatial and horizontal magnitude, speed and world height](profile.png)

Northward error accounts for most of the horizontal discrepancy in the second half. The highest sampled 3D error was 2.872 m. Ground speed comes from the estimator and world height from Gazebo. No real-flight accuracy is claimed.
