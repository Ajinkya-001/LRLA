# Layered Resilient Localization Architecture (LRLA)

![Valley crossing in Gazebo alongside the live RViz navigation display](assets/valley-preview.webp)

<p align="center">
  <em>Crossing the Rivière des Marsouins, Réunion. Gazebo on the left, RViz on the right.</em>
</p>

I built LRLA to see how far a simulated VTOL could fly without a GNSS fix. The aircraft takes off from a known position and heading on the valley rim, follows the river, then heads toward the village and farms. PX4 flies the route using LRLA’s navigation estimate.

<p align="center">
  <img src="https://img.shields.io/badge/ROS_2-Jazzy-22314E?style=flat-square&amp;logo=ros&amp;logoColor=white" alt="ROS 2 Jazzy">
  <img src="https://img.shields.io/badge/PX4-SITL-222222?style=flat-square" alt="PX4 SITL">
  <img src="https://img.shields.io/badge/Gazebo-Harmonic-E56B00?style=flat-square" alt="Gazebo Harmonic">
</p>

## System capabilities

| Component | What it does |
| --- | --- |
| Visual-inertial odometry | OpenVINS tracks relative motion using two forward cameras and the IMU. |
| Optical flow | The downward camera tracks ground features. Gyroscope readings compensate for rotation and measured range gives the motion a scale in metres. |
| Visual terrain matching | ALIKED and LightGlue match features in the downward view to reference imagery. The system also supports coarse image registration. |
| Elevation matching | A terrain filter compares measured ground clearance with the elevation map to constrain position drift. |
| Flight control | PX4 receives LRLA position and velocity through its GPS interface and heading through external vision. Gazebo’s satellite positioning is disabled from startup. |

## Architecture

<p align="center">
  <img src="assets/architecture.svg" width="700" alt="Simulated sensors feed motion estimation and terrain matching. Fusion supplies PX4 with navigation updates. A separate evaluation compares the estimate with Gazebo ground truth.">
</p>

Gazebo renders the valley using IGN aerial photography and elevation data. LRLA searches a different map built from Sentinel-2 imagery and the Copernicus GLO-30 elevation model. A field boundary or patch of forest can look quite different in the two views.

[Aircraft and sensor layout](docs/system.md) · [Map sources and test conditions](docs/method.md)

## Reading the flight display

![RViz showing the terrain mesh, tracked features, aircraft path and position error](assets/rviz.png)

In the valley preview, RViz shows **Optical flow — FUSED** and **Radar TRN — FUSED** while **Visual TRN — NO FIX** is visible. The feature tracks in the camera inset show image motion. A map fix requires a separate match.

The screenshot above is a separate capture. Its **8.16 m** reading is the 3D position error at that instant. The cyan fan illustrates the footprint of a single downward range measurement. The altitude readout comes from Gazebo and the speed comes from LRLA.

## Over open farmland

![Gazebo and RViz side by side as the aircraft crosses open fields near a farm road](assets/farmland-preview.webp)

<p align="center">
  <em>Farmland, Réunion. Watch the tracked points in the upper-right camera view as the road and field edges pass beneath the aircraft.</em>
</p>

## Flight results

![Horizontal position error over time for three simulated flights](results/comparison.png)

| Flight | Simulated time | Median horizontal error | 95th percentile | Maximum observed |
| --- | ---: | ---: | ---: | ---: |
| 24 · Headless | 319.35 s | 2.05 m | 2.48 m | 2.82 m |
| 25 · Partial route | 233.90 s | 0.94 m | 1.35 m | 1.55 m |
| 26 · Presentation | 261.07 s | 1.03 m | 1.72 m | 1.90 m |

These are three separate multicopter-mode flights with different route coverage. Run 25 ended before the farms. Run 26 has no positive visual fix in the sampled status data, so its error figures alone tell us little about the benefit of image matching. Fixed-wing transition and real flight remain untested.

[Flight tracks, 3D errors and distributions](results/README.md) · [How the errors were measured](docs/method.md#scoring)

## GeoTerrain

[GeoTerrain](GeoTerrain/README.md) builds a textured Gazebo world with collision geometry from a georeferenced RGB image and an elevation raster. The included example runs offline.

![Synthetic valley used in the GeoTerrain example, with elevation contours and shaded relief](GeoTerrain/example.png)

GeoTerrain is available under the [MIT license](GeoTerrain/LICENSE). The LRLA navigation code, vehicle configuration and raw flight logs remain private. See [scope and attribution](NOTICE.md).

## Author

**Ajinkya Patil** · [GitHub](https://github.com/Ajinkya-001) · [LinkedIn](https://www.linkedin.com/in/ajinkya-patil-728a19313/) · [ajinkyapatilckl@gmail.com](mailto:ajinkyapatilckl@gmail.com)
