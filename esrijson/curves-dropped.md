# ESRI JSON with true curves reads as features without geometry

Kind: driver bug

Checked on GDAL 3.10.3, Python 3.13.5.

## What happens

An ArcGIS feature service returns arcs as they are when you ask it with `returnTrueCurves=true`. A line or polygon with an arc then comes under `curvePaths` or `curveRings` instead of `paths` or `rings`, and the arc segments are objects like `{"c": [[x, y], [cx, cy]]}`.

The GDAL ESRIJSON driver keeps such a feature and its attributes, but the geometry is gone. No error, no warning, the feature count is right. On Esri's own sample service `Water_Network`, layer 3, 126 of 130 lines came in with geometry and the 4 lines with arcs came in empty. The same happens with `curveRings`, with arc kinds `a` and `b`, and even when a `curvePaths` member holds only plain points and no arc at all.

## Reproduce

Snippet file: `curves-dropped.py`

```python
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
```

Output, as printed (standard output first, then standard error):

```
driver: ESRIJSON  features: 2
id 1 -> LINESTRING (0 0,10 0,10 10)
id 2 -> None
messages from GDAL: []
```

## What to do

Count features with and without geometry after reading, and compare with the number of `curvePaths` and `curveRings` in the file. If you control the request, leave `returnTrueCurves` out (the default is false) and the service sends the arcs already split into vertices. If you only have the file, the arcs have to be turned into vertices before GDAL reads it.

## Sources

- [GDAL ESRIJSON driver page](https://gdal.org/en/stable/drivers/vector/esrijson.html) does not mention curves.
- [ArcGIS REST API, geometry objects](https://developers.arcgis.com/rest/services-reference/enterprise/geometry-objects/) describes `curvePaths`, `curveRings` and the `c`, `a`, `b` segments.
- [GDAL issue #9418](https://github.com/OSGeo/gdal/issues/9418), open since March 2024, about `CreateGeometryFromEsriJson`. The driver reads files the same way. A 2017 gdal-dev thread, "Esri JSON Curves", already said it was not supported.
