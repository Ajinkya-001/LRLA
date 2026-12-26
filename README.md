# LRLA · Layered Resilient Localization Architecture

**Can a simulated VTOL follow a valley, cross a village and reach farmland without receiving GNSS fixes?** LRLA explores that question using vision, inertial measurements and mapped terrain in Gazebo.

ROS 2 Jazzy · Gazebo Sim · PX4 SITL · OpenVINS · Visual terrain navigation

[Flight results](results/README.md) · [Aircraft and navigation](docs/system.md) · [Experimental limits](docs/method.md) · [Build a Gazebo terrain](GeoTerrain/README.md)

![Three flight recordings showing sampled horizontal errors and cumulative distributions](results/comparison.png)

In one recorded flight, **run 24**, the median sampled horizontal position error was **2.05 m** over **319 seconds of simulated time**. The 95th percentile was **2.48 m**. This result applies to a known launch site, a simulated aircraft and an external terrain reference. The recordings differ in coverage and configuration.

## Closing the flight loop

![Sensor inputs, navigation estimates, PX4 control and separate truth evaluation](assets/architecture.svg)

The aircraft starts with a known position and heading. Forward cameras track motion. A downward camera, angular rates and measured range provide ground velocity. Visual registration and terrain elevation comparisons provide opportunities to correct accumulated drift.

LRLA sends its estimated position and velocity to PX4 through a synthetic GPS interface and supplies heading through external vision. PX4 runs its onboard estimator and stabilizes the aircraft. Gazebo truth is reserved for evaluation and visualization. [See what GNSS denial means in this experiment](docs/method.md).

## Inside the simulation

![RViz flight display with error overlay, nadir feature tracks and terrain visualization](assets/rviz.png)

This separate RViz capture shows **8.16 m of 3D error** at one instant. The cyan fan illustrates the range footprint. The RGB inset shows tracked features. The image is included to explain the display, and its run identity is unverified. See [how to read the display](docs/system.md).

## Build a world of your own

[GeoTerrain](GeoTerrain/README.md) is the standalone open-source component in this repository. Supply a georeferenced RGB image and an elevation raster to generate a textured Gazebo world with collision geometry. A synthetic example runs offline.

![Synthetic RGB and elevation inputs and projected terrain preview](GeoTerrain/example.png)

The LRLA navigation implementation, vehicle configuration and raw flight records remain private. See [scope and attribution](NOTICE.md).
