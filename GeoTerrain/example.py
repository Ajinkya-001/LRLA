"""Generate a small fictitious river valley with no downloaded data."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from osgeo import gdal, osr
import numpy as np

from geoterrain import build


def generate(folder):
    y, x = np.mgrid[1:-1:512j, -1:1:512j]
    river = abs(x - .25*np.sin(5*y))
    hills = .5 + .25*np.cos(8*x-6*y) + .25*np.sin(13*x+8*y)
    z = 90 + 160*river**1.4 + 30*hills*river - 6*y
    image = np.array([55+95*hills, 100+60*hills, 56+24*hills])
    image[:, river < .04] = np.array([[35], [114], [145]])
    crs = osr.SpatialReference()
    crs.ImportFromEPSG(32631)
    for name, data, kind in [("image", image, gdal.GDT_Byte), ("dem", z[None], gdal.GDT_Float32)]:
        ds = gdal.GetDriverByName("GTiff").Create(str(folder/(name+".tif")), 512, 512, len(data), kind)
        ds.SetProjection(crs.ExportToWkt())
        ds.SetGeoTransform([498976, 4, 0, 1024, 0, -4])
        for i, band in enumerate(data):
            ds.GetRasterBand(i+1).WriteArray(band)
        ds = None


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        root = Path(temp)
        generate(root)
        build(root/"image.tif", root/"dem.tif", Path(sys.argv[1]), (0, 3), 1900,
              "river", resolution=257, texture=512)
