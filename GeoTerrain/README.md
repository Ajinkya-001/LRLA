# GeoTerrain

**Author and maintainer** · Ajinkya Patil · [ajinkyapatilckl@gmail.com](mailto:ajinkyapatilckl@gmail.com)

**Georeferenced RGB image + elevation raster → portable Gazebo Sim world**

GeoTerrain generates a static textured landscape with matching visual and collision heightmaps. It uses GDAL to align both inputs in a local UTM grid. There is no ROS, PX4 or LRLA dependency.

![Synthetic texture, contours and shaded relief of the same river valley](example.png)

The three panels show the same synthetic valley. The contour lines and shaded relief are derived from the exported elevation grid.

## Try a synthetic valley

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

## Use your own data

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

[MIT license](LICENSE) applies to GeoTerrain. Supply imagery and elevation data you have permission to use.
