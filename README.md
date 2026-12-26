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

### Aircraft and sensors

The simulated VTOL has four lift rotors and a forward propulsion motor. All three surveys used multicopter mode. With the downward camera pointing straight down at 100 m above level ground, the image spans roughly 140 m. The drawing illustrates viewing angles and approximate camera placement.

![Forward camera directions and downward camera footprint](assets/aircraft.svg)

| Sensor or reference | Nominal input | Role |
| --- | --- | --- |
| Inertial measurement unit | Accelerometer and gyroscope, 250 Hz | Propagate motion and compensate camera rotation |
| Forward cameras | Two outward-facing monochrome views, 640 × 480 at 20 Hz | OpenVINS visual-inertial odometry for relative motion |
| Nadir camera | Downward RGB, 640 × 480 at 20 Hz | Optical flow, image registration and operator preview |
| Rangefinder | One simulated downward ray, 5 Hz | Metric scale for image motion and terrain clearance comparison |
| Magnetic and pressure sensors | 50 Hz model settings | Heading and relative altitude support |
| Imagery and elevation | Preloaded reference data | Compare current observations to mapped terrain |

These are nominal sensor rates. Delivery depends on compute load. All three flights had OpenVINS enabled and simulated Doppler velocity aiding disabled.

### What GNSS denial means here

The launch coordinates and initial heading are known. From startup, Gazebo’s satellite positioning is disabled. LRLA combines inertial measurements with the motion and terrain updates it accepts. It sends its own position and velocity estimates to PX4 as synthetic GPS messages. PX4 uses those estimates to fly the route.

The valley presents two challenges for image matching. The ground drops away quickly, changing the scale of the camera image, and the reference map differs from the scenery the camera sees.

| | Imagery | Elevation |
| --- | --- | --- |
| Gazebo scene | IGN Géoplateforme orthophotography | IGN LiDAR HD |
| LRLA reference | Sentinel-2, 7 September 2025 | Copernicus GLO-30 |

The two sources can differ in resolution, vegetation, acquisition date and height reference. Image and elevation matching can share measurements and prior estimates, so their corrections may be correlated.

## Reading the flight display

![RViz showing the terrain mesh, tracked features, aircraft path and position error](assets/rviz.png)

The **orange line** traces LRLA’s estimate. The **mint line** traces Gazebo ground truth. The screenshot is a separate capture with **8.16 m** of 3D error at that instant. Its flight ID is unknown.

| RViz readout | How to read it |
| --- | --- |
| Drift X, Y, Z | Estimate minus aligned ground truth. Positive X is north, positive Y is east and positive Z is up. The plotted paths use east, north, up coordinates. |
| Absolute drift | Straight-line distance between the two positions in 3D. |
| Altitude and speed | Altitude is Gazebo world height. Ground speed comes from LRLA. |
| Camera inset | Points show tracked features. A visual map fix requires a separate match, which fusion can accept or reject. |
| Cyan fan and mesh | The fan illustrates a single range reading. Mesh placement can use simulated returns and ground-truth transforms, so the display alone cannot demonstrate independent terrain reconstruction. |

In the valley preview, RViz shows **Optical flow — FUSED** and **Radar TRN — FUSED** while **Visual TRN — NO FIX** is visible.

## Over open farmland

![Gazebo and RViz side by side as the aircraft crosses open fields near a farm road](assets/farmland-preview.webp)

<p align="center">
  <em>Farmland, Réunion. Watch the tracked points in the upper-right camera view as the road and field edges pass beneath the aircraft.</em>
</p>

## Flight results

In the longest recording, **run 24**, the median horizontal error was **2.05 m** over **319 seconds** of simulated flight. The largest sampled horizontal error was **2.82 m**, near the middle of the flight.

![Horizontal position error over time for three simulated flights](results/comparison.png)

Each row covers the first through last scored sample. The flights covered different portions of the route. Run 25 ended before the farms, so the three rows cannot establish which configuration performed best.

| Run | Scored samples | Simulated span | Horizontal median / p95 / max (m) | 3D median / p95 / max (m) |
| --- | ---: | ---: | --- | --- |
| 24 · headless | 1,140 | 319.35 s | 2.047 / 2.484 / 2.817 | 2.118 / 2.547 / 2.872 |
| 25 · partial | 915 | 233.90 s | 0.941 / 1.351 / 1.552 | 1.047 / 1.435 / 1.633 |
| 26 · presentation | 1,085 | 261.07 s | 1.031 / 1.716 / 1.895 | 1.139 / 1.780 / 1.979 |

The logger recorded coarse position-fix diagnostics in runs 24 and 25. Run 26 showed no positive visual fix in the sampled status field. Sampling can miss brief updates or repeat a status, so these records cannot tell us how many corrections fusion accepted or how much visual matching helped.

### How often was horizontal error below 2 m?

In run 24, **44.8%** of scored samples fell below 2 m. Every scored sample in runs 25 and 26 fell below that threshold. To check another threshold, pick an error on the horizontal axis and read the percentage on each curve.

![Percentage of samples within each horizontal error threshold](results/distribution.png)

### Run 24 ground track

The paths overlap at the scale of the whole route. The 30 m detail view shows the separation near the end of the flight. This plot uses the latest estimate available at logging time and aligns Gazebo’s track to the launch point.

![Gazebo and LRLA ground tracks with a close-up near the endpoint](results/track.png)

### Run 24 flight profile

Most of the horizontal error in the second half came from the north component. The largest sampled **3D error was 2.872 m**. The error traces use time-matched positions. Speed comes from LRLA and world height from Gazebo.

![North, east and vertical errors, ground speed and world height over time](results/profile.png)

### How I measured error

1. Match the estimator's simulation time to the nearest available Gazebo aircraft odometry sample within 80 ms. Subtract the configured launch coordinates from truth.
2. Compute signed estimate-minus-reference differences in metres. Horizontal error is the norm of north and east differences. Spatial error includes the vertical difference.
3. Sample diagnostics about twice per wall second. Keep armed, denied rows with finite horizontal and spatial errors and remove repeated error timestamps.
4. Report the median, nearest-rank 95th percentile and maximum of retained samples. Each retained row has equal weight. Varying simulation speed can change the sampling density.

The recorded maximum can miss short excursions. At 15 m/s, 80 ms corresponds to 1.2 m of travel. The timing tolerance matters when interpreting metre-scale errors.

### Limits of the experiment

These flights cover simulated multicopter operation from a known start. They leave open how the system handles an unknown launch location, radio interference, a fixed-wing transition, completely featureless terrain or real flight.

The logs lack a fixed route revision, commands for every phase and a record of each accepted measurement. To isolate the effect of each sensor, I would repeat the same route at the same speed with individual aids switched on and off, include failed runs and score each terrain type separately.

A separate static camera check exposed a mismatch between an older test calibration and the current simulated camera. A diagnostic using fresh captures and the model-derived focal length passed on seven views. The original check still failed. Static same-scene image results are excluded from the flight statistics.

## GeoTerrain

GeoTerrain generates a static textured landscape with matching visual and collision heightmaps. It uses GDAL to align both inputs in a local UTM grid. There is no ROS, PX4 or LRLA dependency.

![Synthetic texture, contours and shaded relief of the same river valley](GeoTerrain/example.png)

The three panels show the same synthetic valley. The contour lines and shaded relief are derived from the exported elevation grid.

<details>
<summary><strong>Build the example valley or use your own imagery and elevation data</strong></summary>

### Try a synthetic valley

On Ubuntu with Python 3, install the system packages for GDAL, NumPy and OpenCV. Run the following from the repository root.

```bash
sudo apt install python3-gdal python3-numpy python3-opencv
python3 -m unittest discover -s GeoTerrain -v
python3 GeoTerrain/example.py build/river
cd build/river
gz sdf -k world.sdf
gz sim -r world.sdf
```

The example synthesizes a river, hills and colored terrain with no downloaded data. The last two commands require Gazebo Sim and the SDF command-line tools. Use a fresh destination each time. The terrain alone has no vehicle or spawn pad. If the camera starts below the surface, move the view above the maximum relief listed in the metadata.

### Use your own data

Back at the repository root, choose a center covered by both rasters. The example coordinates are on Réunion. Substitute your own paths and center as needed.

```bash
python3 GeoTerrain/geoterrain.py \
  --image data/orthophoto.tif --dem data/elevation.tif \
  --center -21.047688624 55.671834557 --size 5000 \
  --name valley --resolution 1025 --texture 2048 \
  --output build/valley
cd build/valley
gz sdf -k world.sdf
gz sim -r world.sdf
```

| Argument | Meaning |
| --- | --- |
| `--image` | Georeferenced three-band 8-bit RGB raster in red, green, blue order. Remove alpha or extra spectral bands first |
| `--dem` | Single-band elevation raster with physical heights in metres. Apply any source scale and offsets before import |
| `--center` | WGS84 latitude followed by longitude in decimal degrees. Latitude range −80 to 84 |
| `--size` | Positive square width in metres, at most 50,000 |
| `--name` | SDF world identifier, default `terrain`. Start with a letter and use letters, digits or underscores |
| `--resolution` | Vertices per side. Choose 129, 257, 513, 1025, 2049 or 4097. Default 1025 |
| `--texture` | Texture side in pixels, 64–8192. Default 2048 |
| `--output` | New directory to create. Existing outputs are rejected |

### What the exporter does

1. Choose a UTM zone from center longitude and hemisphere. Transform the center from WGS84. Both inputs must have an affine geotransform and CRS.
2. Warp both rasters with bilinear interpolation. The texture covers the requested square. DEM vertices include both boundaries, so provide a margin of at least half a grid cell on each edge. Incomplete output coverage, invalid elevations and zero relief are rejected.
3. Normalize elevations into a 16-bit grayscale PNG. World Z zero is the minimum sampled elevation. The SDF relief is the maximum minus the minimum. Grid spacing is `size / (resolution - 1)` metres. World X increases toward grid east and Y toward grid north.
4. Export `world.sdf`, `height.png`, `color.png`, a flat `normal.png` and `terrain.json` with grid, bounds information and height reference. Keep these files together. The SDF refers to neighboring assets by filename.

For the most portable results, use modest square regions within one UTM zone. Grid north can differ from true north. Confirm the input vertical datum before interpreting world heights geographically. The tool performs no geoid conversion, cloud removal, void filling, vegetation placement, building extrusion or terrain tiling. Finer output spacing does not reconstruct missing terrain detail. High resolutions increase memory and rendering cost.

### Validation

The included tests cover synthetic export, shared visual and collision geometry, full 16-bit scaling, output protection, coverage rejection and grid-size validation. Gazebo Sim 8 was the local test environment. Validate orientation and scale against known landmarks before using your own maps in an experiment.

</details>

## Scope and attribution

GeoTerrain is available under the [MIT license](GeoTerrain/LICENSE). Use imagery and elevations you have permission to use. The license covers GeoTerrain only. The LRLA navigation implementation, vehicle configuration and raw flight logs remain private.

The external image reference is Sentinel-2 scene `S2C_T40KCB_20250907T063523_L2A`. The flight captures show the rendered IGN terrain. The original rasters are excluded.

The demonstration uses ROS 2, Gazebo Sim, RViz, PX4 SITL, OpenVINS, ALIKED and LightGlue. Those projects retain their respective licenses. Their source, model weights and aircraft meshes are outside this distribution.

## Author

**Ajinkya Patil** · [GitHub](https://github.com/Ajinkya-001) · [LinkedIn](https://www.linkedin.com/in/ajinkya-patil-728a19313/) · [ajinkyapatilckl@gmail.com](mailto:ajinkyapatilckl@gmail.com)
