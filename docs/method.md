# How the flights were evaluated

[Overview](../README.md) · [Measured results](../results/README.md)

## Experimental conditions

The scene represents the Rivière des Marsouins area on Réunion. The survey starts high on a valley rim, climbs, passes over the river and continues toward village and agricultural terrain. The choice of scene exposes the cameras to steep relief, changing image scale and repeated field patterns.

All three recordings used startup GNSS denial, OpenVINS enabled, simulated Doppler velocity aiding disabled and LRLA feedback to PX4 SITL. The configured launch coordinates and initial yaw are known in advance. Native Gazebo satellite positioning is disabled in this mode. The synthetic GPS messages sent to PX4 encode LRLA estimates. This experiment does not address unknown-location initialization or radio interference.

The scene uses IGN orthophotography and elevation. The selected external reference uses Sentinel-2 imagery from 7 September 2025 and Copernicus GLO-30 surface elevations. The reference and scene can disagree in date, spatial resolution, vegetation and height datum. Elevation and image processing can share priors and measurements.

## Scoring

1. Match the estimator's simulation time to the nearest available Gazebo aircraft odometry sample within 80 ms. Subtract the configured launch coordinates from truth.
2. Compute signed estimate-minus-reference differences in metres. Horizontal error is the norm of north and east differences. Spatial error includes the vertical difference.
3. Sample diagnostics about twice per wall second. Keep armed, denied rows with finite horizontal and spatial errors and remove repeated error timestamps.
4. Report the median, nearest-rank 95th percentile and maximum of retained samples. Each retained row has equal weight. Varying simulation speed can change the sampling density.

The recorded maximum can miss short excursions. At 15 m/s, 80 ms corresponds to 1.2 m of travel. The timing tolerance matters when interpreting metre-scale errors.

## What still needs testing

The data do not establish a guaranteed error bound, full transition performance, operation over completely featureless ground or performance on real aircraft. The recordings lack a pinned route revision, commands for every flight phase and per-measurement acceptance records. A controlled comparison would repeat identical routes and speeds with individual aids enabled and disabled, include failed runs and score each terrain segment separately.

A separate static camera check exposed a mismatch between an older test calibration and the current simulated camera. A diagnostic using fresh captures and the model-derived focal length passed on seven views. The original check still failed. Static same-scene image results are excluded from the flight statistics.
