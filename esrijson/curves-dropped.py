import json, os, tempfile
from osgeo import gdal, ogr

gdal.UseExceptions()
said = []
gdal.PushErrorHandler(lambda cls, no, msg: said.append(msg))

doc = {
    "geometryType": "esriGeometryPolyline",
    "spatialReference": {"wkid": 3857},
    "fields": [{"name": "id", "type": "esriFieldTypeInteger"}],
    "features": [
        {"attributes": {"id": 1},
         "geometry": {"paths": [[[0, 0], [10, 0], [10, 10]]]}},
        {"attributes": {"id": 2},
         "geometry": {"curvePaths": [[[0, 0], [10, 0],
                                      {"c": [[10, 10], [12, 4]]}]]}},
    ],
}
path = os.path.join(tempfile.mkdtemp(), "lines.json")
with open(path, "w") as f:
    json.dump(doc, f)

ds = ogr.Open(path)
layer = ds.GetLayer(0)
print("driver:", ds.GetDriver().GetName(), " features:", layer.GetFeatureCount())
for feat in layer:
    g = feat.GetGeometryRef()
    print("id", feat.GetField("id"), "->", g.ExportToWkt() if g else None)
print("messages from GDAL:", said)
