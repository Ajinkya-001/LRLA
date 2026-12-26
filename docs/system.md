# Aircraft and navigation

[Overview](../README.md) · [Evaluation](method.md) · [Results](../results/README.md)

![Camera viewing directions and approximate downward footprint](../assets/aircraft.svg)

The schematic shows viewing angles. Camera positions are illustrative. At 100 m above level ground with the optical axis vertical, the downward image covers roughly 140 m across.

The simulated standard VTOL uses four lift rotors and a forward propulsion motor. The survey exercises multicopter flight. A fixed-wing transition requires a separate evaluation.

| Sensor or reference | Nominal input | Role |
| --- | --- | --- |
| Inertial measurement unit | Accelerometer and gyroscope, 250 Hz | Propagate motion and compensate camera rotation |
| Forward cameras | Two outward-facing monochrome views, 640 × 480 at 20 Hz | OpenVINS visual-inertial odometry for relative motion |
| Nadir camera | Downward RGB, 640 × 480 at 20 Hz | Optical flow, image registration and operator preview |
| Rangefinder | One simulated downward ray, 5 Hz | Metric scale for image motion and terrain clearance comparison |
| Magnetic and pressure sensors | 50 Hz model settings | Heading and relative altitude support |
| Imagery and elevation | Preloaded reference data | Compare current observations to mapped terrain |

The rates describe simulated sensors. Delivery rates depend on compute load. A separate simulated bottom-tracking velocity option was disabled in the reported experiments.

## What each layer contributes

- **Short-term motion.** Inertial measurements respond to fast motion. Optical flow measures movement relative to the ground. Forward-camera odometry can provide backup motion information during gaps.
- **Map position.** The image matcher compares the downward view with mapped terrain. The project uses ALIKED and LightGlue for feature correspondence and also supports coarse image registration. A range-based terrain filter compares clearance against mapped elevations.
- **Flight feedback.** The estimator combines usable observations. PX4 receives the resulting navigation feedback and executes the survey. Completing the route does not by itself establish localization accuracy.

## Reading the flight display

The orange path is the estimate and the mint path is simulator truth. Both are drawn in local east, north, up coordinates. The drift readout uses X north, Y east, Z up. Positive values mean the estimate lies north, east or above its aligned reference. Absolute drift is the three-dimensional distance.

Altitude is Gazebo world height. Ground speed is estimated. The corner camera view indicates recent image matching and current track activity. A match can still be rejected by fusion. The rendered fan illustrates the footprint of a single range reading. The display mesh can use raw simulated beam returns and truth transforms for placement. It is unsuitable as evidence of an independently reconstructed map.
