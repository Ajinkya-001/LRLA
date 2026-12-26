import tempfile
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

import cv2
from example import generate
from geoterrain import build


class TerrainTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        generate(self.root)

    def export(self, size=1900, resolution=257):
        return build(self.root/"image.tif", self.root/"dem.tif", self.root/"out",
                     (0, 3), size, resolution=resolution, texture=512)

    def test_height_and_geometry(self):
        info = self.export()
        self.assertEqual(info["projected_crs"], "EPSG:32631")
        out = self.root/"out"
        data = cv2.imread(str(out/"height.png"), -1)
        self.assertEqual(data.shape, (257, 257))
        self.assertEqual((data.min(), data.max()), (0, 65535))
        maps = ET.parse(out/"world.sdf").findall(".//heightmap")
        self.assertEqual(len(maps), 2)
        self.assertEqual(maps[0].findtext("size"), maps[1].findtext("size"))
        self.assertTrue(all((out/m.findtext("uri")).is_file() for m in maps))
        with self.assertRaises(ValueError):
            self.export()

    def test_incomplete_coverage(self):
        with self.assertRaises(ValueError):
            self.export(4000)
        self.assertFalse((self.root/"out").exists())

    def test_invalid_resolution(self):
        with self.assertRaises(ValueError):
            self.export(resolution=256)
