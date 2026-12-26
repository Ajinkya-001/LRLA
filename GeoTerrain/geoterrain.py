"""Export a north-up georeferenced square to a portable Gazebo Sim world."""
import argparse
import json
import math
from pathlib import Path
import re
import tempfile
import xml.etree.ElementTree as ET

import cv2
import numpy as np
from osgeo import gdal, osr

__author__ = "Ajinkya Patil"
__email__ = "ajinkyapatilckl@gmail.com"

gdal.UseExceptions()


def sample(path, bands, epsg, center, span, count, endpoint=False):
    source = gdal.Open(str(path))
    if not source.GetProjection() or source.GetGeoTransform(can_return_null=True) is None:
        raise ValueError(f"{path} needs a CRS and affine georeferencing")
    if source.RasterCount != bands:
        raise ValueError(f"Expected {bands} bands in {path}")
    if bands == 3 and any(source.GetRasterBand(i).DataType != gdal.GDT_Byte for i in (1, 2, 3)):
        raise ValueError("Imagery must be 8-bit RGB")
    # Terrain vertices include both boundaries. Image texels cover the square.
    radius = span / 2 * (count / (count - 1) if endpoint else 1)
    x, y = center
    dataset = gdal.Warp("", source, format="MEM", dstSRS=f"EPSG:{epsg}",
                        outputBounds=(x-radius, y-radius, x+radius, y+radius),
                        width=count, height=count, dstAlpha=True, resampleAlg="bilinear",
                        outputType=gdal.GDT_Float32 if endpoint else gdal.GDT_Byte)
    data = dataset.ReadAsArray()
    if data.shape != (bands+1, count, count) or not data[-1].all() or not np.isfinite(data).all():
        raise ValueError(f"Incomplete or invalid raster coverage in {path}")
    return data[:-1]


def build(image, dem, output, center, size, name="terrain", resolution=1025, texture=2048):
    if not re.fullmatch("[a-zA-Z][a-zA-Z0-9_]*", name):
        raise ValueError("Use a name starting with a letter, with letters, digits or underscores")
    if output.exists():
        raise ValueError("Choose a new output directory")
    if resolution not in (129, 257, 513, 1025, 2049, 4097) or not 64 <= texture <= 8192:
        raise ValueError("Use 2^n+1 vertices (129–4097) and a 64–8192 pixel texture")
    lat, lon = center
    if not (-80 <= lat <= 84 and -180 <= lon <= 180 and 0 < size <= 50000):
        raise ValueError("Check latitude (-80..84), longitude (-180..180) and size (0..50000 m)")
    epsg = (32600 if lat >= 0 else 32700) + min(60, int((lon+180)//6)+1)
    geo, grid = osr.SpatialReference(), osr.SpatialReference()
    geo.ImportFromEPSG(4326)
    grid.ImportFromEPSG(epsg)
    geo.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    xy = osr.CoordinateTransformation(geo, grid).TransformPoint(lon, lat)[:2]
    heights = sample(dem, 1, epsg, xy, size, resolution, True)[0].astype(float)
    low, high = float(heights.min()), float(heights.max())
    relief = high - low
    if relief <= 0:
        raise ValueError("The selected elevation grid is flat")
    heightmap = np.rint((heights-low)*65535/relief).astype(np.uint16)
    rgb = sample(image, 3, epsg, xy, size, texture)
    world = ET.Element("sdf", version="1.10")
    scene = ET.SubElement(world, "world", name=name)
    for key, kind in [("physics", "Physics"), ("user-commands", "UserCommands"),
                      ("scene-broadcaster", "SceneBroadcaster"), ("sensors", "Sensors")]:
        plugin = ET.SubElement(scene, "plugin", filename=f"gz-sim-{key}-system",
                               name=f"gz::sim::systems::{kind}")
        if kind == "Sensors":
            ET.SubElement(plugin, "render_engine").text = "ogre2"
    origin = ET.SubElement(scene, "spherical_coordinates")
    for key, value in dict(surface_model="EARTH_WGS84", latitude_deg=lat, longitude_deg=lon,
                           elevation=low, heading_deg=0).items():
        ET.SubElement(origin, key).text = str(value)
    sun = ET.SubElement(scene, "light", name="sun", type="directional")
    ET.SubElement(sun, "direction").text = "-0.3 0.2 -1"
    ET.SubElement(sun, "diffuse").text = "0.9 0.9 0.9 1"
    model = ET.SubElement(scene, "model", name="landscape")
    ET.SubElement(model, "static").text = "true"
    link = ET.SubElement(model, "link", name="surface")
    for kind in ("visual", "collision"):
        node = ET.SubElement(link, kind, name=kind)
        hm = ET.SubElement(ET.SubElement(node, "geometry"), "heightmap")
        ET.SubElement(hm, "uri").text = "height.png"
        ET.SubElement(hm, "size").text = f"{size} {size} {relief}"
        if kind == "visual":
            material = ET.SubElement(hm, "texture")
            for key, value in dict(diffuse="color.png", normal="normal.png", size=size).items():
                ET.SubElement(material, key).text = str(value)
    ET.indent(world)
    metadata = dict(center_lat_lon=center, projected_crs=f"EPSG:{epsg}", center_xy_m=xy,
                    size_m=size, height_samples=resolution, texture_pixels=texture,
                    min_height_m=low, max_height_m=high, world_z_zero_m=low)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        root = Path(folder)
        flat_normal = np.full((4, 4, 3), [255, 128, 128], np.uint8)
        for file, data in [("height.png", heightmap), ("color.png", rgb[::-1].transpose(1,2,0)),
                           ("normal.png", flat_normal)]:
            if not cv2.imwrite(str(root/file), data):
                raise OSError(file)
        (root/"terrain.json").write_text(json.dumps(metadata, indent=2)+"\n")
        ET.ElementTree(world).write(root/"world.sdf", encoding="utf-8", xml_declaration=True)
        root.rename(output)
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("image", "dem", "output"):
        parser.add_argument("--"+arg, type=Path, required=True)
    parser.add_argument("--center", nargs=2, type=float, metavar=("LAT", "LON"), required=True)
    parser.add_argument("--size", type=float, required=True, help="Square side in metres")
    parser.add_argument("--resolution", type=int, default=1025)
    parser.add_argument("--texture", type=int, default=2048)
    parser.add_argument("--name", default="terrain")
    try:
        print(json.dumps(build(**vars(parser.parse_args())), indent=2))
    except (ValueError, RuntimeError, OSError) as exc:
        parser.error(str(exc))
