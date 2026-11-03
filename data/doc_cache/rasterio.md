- [Home](https://rasterio.readthedocs.io/en/latest/index.html)
- [Python API Reference](https://rasterio.readthedocs.io/en/latest/api/index.html)
- rasterio package
- [View page source](https://rasterio.readthedocs.io/en/latest/_sources/api/rasterio.rst.txt)

* * *

# rasterio package [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html\#rasterio-package "Link to this heading")

## Subpackages [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html\#subpackages "Link to this heading")

- [rio CLI](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.html)
  - [rio blocks](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.blocks.html)
  - [rio bounds](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.bounds.html)
  - [rio calc](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.calc.html)
  - [rio clip](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.clip.html)
  - [rio convert](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.convert.html)
  - [rio create](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.create.html)
  - [rio edit\_info](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.edit_info.html)
  - [rio env](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.env.html)
  - [rio gcps](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.gcps.html)
  - [rio info](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.info.html)
  - [rio insp](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.insp.html)
  - [rio mask](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.mask.html)
  - [rio merge](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.merge.html)
  - [rio overview](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.overview.html)
  - [rio rasterize](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.rasterize.html)
  - [rio rm](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.rm.html)
  - [rio sample](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.sample.html)
  - [rio shapes](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.shapes.html)
  - [rio stack](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.stack.html)
  - [rio transform](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.transform.html)
  - [rio warp](https://rasterio.readthedocs.io/en/latest/api/rasterio.rio.warp.html)

## Submodules [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html\#submodules "Link to this heading")

- [rasterio.abc module](https://rasterio.readthedocs.io/en/latest/api/rasterio.abc.html)
- [rasterio.cache module](https://rasterio.readthedocs.io/en/latest/api/rasterio.cache.html)
  - [`invalidate()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.cache.html#rasterio.cache.invalidate)
  - [`invalidate_all()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.cache.html#rasterio.cache.invalidate_all)
- [rasterio.control module](https://rasterio.readthedocs.io/en/latest/api/rasterio.control.html)
  - [`GroundControlPoint`](https://rasterio.readthedocs.io/en/latest/api/rasterio.control.html#rasterio.control.GroundControlPoint)
    - [`GroundControlPoint.asdict()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.control.html#rasterio.control.GroundControlPoint.asdict)
- [rasterio.coords module](https://rasterio.readthedocs.io/en/latest/api/rasterio.coords.html)
  - [`BoundingBox`](https://rasterio.readthedocs.io/en/latest/api/rasterio.coords.html#rasterio.coords.BoundingBox)
    - [`BoundingBox.bottom`](https://rasterio.readthedocs.io/en/latest/api/rasterio.coords.html#rasterio.coords.BoundingBox.bottom)
    - [`BoundingBox.left`](https://rasterio.readthedocs.io/en/latest/api/rasterio.coords.html#rasterio.coords.BoundingBox.left)
    - [`BoundingBox.right`](https://rasterio.readthedocs.io/en/latest/api/rasterio.coords.html#rasterio.coords.BoundingBox.right)
    - [`BoundingBox.top`](https://rasterio.readthedocs.io/en/latest/api/rasterio.coords.html#rasterio.coords.BoundingBox.top)
  - [`disjoint_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.coords.html#rasterio.coords.disjoint_bounds)
- [rasterio.crs module](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html)
  - [`CRS`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS)
    - [`CRS.data`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.data)
    - [`CRS.equals()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.equals)
    - [`CRS.from_authority()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.from_authority)
    - [`CRS.from_dict()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.from_dict)
    - [`CRS.from_epsg()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.from_epsg)
    - [`CRS.from_proj4()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.from_proj4)
    - [`CRS.from_string()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.from_string)
    - [`CRS.from_user_input()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.from_user_input)
    - [`CRS.from_wkt()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.from_wkt)
    - [`CRS.geodetic_crs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.geodetic_crs)
    - [`CRS.get()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.get)
    - [`CRS.is_epsg_code`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.is_epsg_code)
    - [`CRS.is_geographic`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.is_geographic)
    - [`CRS.is_projected`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.is_projected)
    - [`CRS.is_valid`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.is_valid)
    - [`CRS.items()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.items)
    - [`CRS.linear_units`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.linear_units)
    - [`CRS.linear_units_factor`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.linear_units_factor)
    - [`CRS.to_authority()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.to_authority)
    - [`CRS.to_dict()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.to_dict)
    - [`CRS.to_epsg()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.to_epsg)
    - [`CRS.to_proj4()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.to_proj4)
    - [`CRS.to_string()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.to_string)
    - [`CRS.to_wkt()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.to_wkt)
    - [`CRS.units_factor`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.units_factor)
    - [`CRS.wkt`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS.wkt)
  - [`auth_preference()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.auth_preference)
  - [`epsg_treats_as_latlong()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.epsg_treats_as_latlong)
  - [`epsg_treats_as_northingeasting()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.epsg_treats_as_northingeasting)
- [rasterio.drivers module](https://rasterio.readthedocs.io/en/latest/api/rasterio.drivers.html)
  - [`driver_from_extension()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.drivers.html#rasterio.drivers.driver_from_extension)
  - [`is_blacklisted()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.drivers.html#rasterio.drivers.is_blacklisted)
  - [`raster_driver_extensions()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.drivers.html#rasterio.drivers.raster_driver_extensions)
- [rasterio.dtypes module](https://rasterio.readthedocs.io/en/latest/api/rasterio.dtypes.html)
  - [`can_cast_dtype()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.dtypes.html#rasterio.dtypes.can_cast_dtype)
  - [`check_dtype()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.dtypes.html#rasterio.dtypes.check_dtype)
  - [`get_minimum_dtype()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.dtypes.html#rasterio.dtypes.get_minimum_dtype)
  - [`in_dtype_range()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.dtypes.html#rasterio.dtypes.in_dtype_range)
  - [`is_ndarray()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.dtypes.html#rasterio.dtypes.is_ndarray)
  - [`validate_dtype()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.dtypes.html#rasterio.dtypes.validate_dtype)
- [rasterio.enums module](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html)
  - [`ColorInterp`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp)
    - [`ColorInterp.Cb`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.Cb)
    - [`ColorInterp.Cr`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.Cr)
    - [`ColorInterp.Y`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.Y)
    - [`ColorInterp.alpha`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.alpha)
    - [`ColorInterp.black`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.black)
    - [`ColorInterp.blue`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.blue)
    - [`ColorInterp.coastal`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.coastal)
    - [`ColorInterp.cyan`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.cyan)
    - [`ColorInterp.gray`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.gray)
    - [`ColorInterp.green`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.green)
    - [`ColorInterp.grey`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.grey)
    - [`ColorInterp.hue`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.hue)
    - [`ColorInterp.lightness`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.lightness)
    - [`ColorInterp.lwir`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.lwir)
    - [`ColorInterp.magenta`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.magenta)
    - [`ColorInterp.mwir`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.mwir)
    - [`ColorInterp.nir`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.nir)
    - [`ColorInterp.other_ir`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.other_ir)
    - [`ColorInterp.palette`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.palette)
    - [`ColorInterp.pan`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.pan)
    - [`ColorInterp.red`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.red)
    - [`ColorInterp.rededge`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.rededge)
    - [`ColorInterp.sar_c`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.sar_c)
    - [`ColorInterp.sar_k`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.sar_k)
    - [`ColorInterp.sar_ka`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.sar_ka)
    - [`ColorInterp.sar_ku`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.sar_ku)
    - [`ColorInterp.sar_l`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.sar_l)
    - [`ColorInterp.sar_p`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.sar_p)
    - [`ColorInterp.sar_s`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.sar_s)
    - [`ColorInterp.sar_x`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.sar_x)
    - [`ColorInterp.saturation`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.saturation)
    - [`ColorInterp.swir`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.swir)
    - [`ColorInterp.tir`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.tir)
    - [`ColorInterp.undefined`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.undefined)
    - [`ColorInterp.yellow`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.ColorInterp.yellow)
  - [`Compression`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression)
    - [`Compression.ccittfax3`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.ccittfax3)
    - [`Compression.ccittfax4`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.ccittfax4)
    - [`Compression.ccittrle`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.ccittrle)
    - [`Compression.deflate`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.deflate)
    - [`Compression.jpeg`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.jpeg)
    - [`Compression.jpeg2000`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.jpeg2000)
    - [`Compression.lerc`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.lerc)
    - [`Compression.lerc_deflate`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.lerc_deflate)
    - [`Compression.lerc_zstd`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.lerc_zstd)
    - [`Compression.lzma`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.lzma)
    - [`Compression.lzw`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.lzw)
    - [`Compression.none`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.none)
    - [`Compression.packbits`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.packbits)
    - [`Compression.webp`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.webp)
    - [`Compression.zstd`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Compression.zstd)
  - [`Interleaving`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Interleaving)
    - [`Interleaving.band`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Interleaving.band)
    - [`Interleaving.line`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Interleaving.line)
    - [`Interleaving.pixel`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Interleaving.pixel)
    - [`Interleaving.tile`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Interleaving.tile)
  - [`MaskFlags`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.MaskFlags)
    - [`MaskFlags.all_valid`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.MaskFlags.all_valid)
    - [`MaskFlags.alpha`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.MaskFlags.alpha)
    - [`MaskFlags.nodata`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.MaskFlags.nodata)
    - [`MaskFlags.per_dataset`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.MaskFlags.per_dataset)
  - [`MergeAlg`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.MergeAlg)
    - [`MergeAlg.add`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.MergeAlg.add)
    - [`MergeAlg.replace`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.MergeAlg.replace)
  - [`OverviewResampling`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling)
    - [`OverviewResampling.average`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling.average)
    - [`OverviewResampling.bilinear`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling.bilinear)
    - [`OverviewResampling.cubic`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling.cubic)
    - [`OverviewResampling.cubic_spline`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling.cubic_spline)
    - [`OverviewResampling.gauss`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling.gauss)
    - [`OverviewResampling.lanczos`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling.lanczos)
    - [`OverviewResampling.mode`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling.mode)
    - [`OverviewResampling.nearest`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling.nearest)
    - [`OverviewResampling.rms`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.OverviewResampling.rms)
  - [`PhotometricInterp`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.PhotometricInterp)
    - [`PhotometricInterp.black`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.PhotometricInterp.black)
    - [`PhotometricInterp.cielab`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.PhotometricInterp.cielab)
    - [`PhotometricInterp.cmyk`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.PhotometricInterp.cmyk)
    - [`PhotometricInterp.icclab`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.PhotometricInterp.icclab)
    - [`PhotometricInterp.itulab`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.PhotometricInterp.itulab)
    - [`PhotometricInterp.rgb`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.PhotometricInterp.rgb)
    - [`PhotometricInterp.white`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.PhotometricInterp.white)
    - [`PhotometricInterp.ycbcr`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.PhotometricInterp.ycbcr)
  - [`Resampling`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling)
    - [`Resampling.average`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.average)
    - [`Resampling.bilinear`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.bilinear)
    - [`Resampling.cubic`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.cubic)
    - [`Resampling.cubic_spline`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.cubic_spline)
    - [`Resampling.gauss`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.gauss)
    - [`Resampling.lanczos`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.lanczos)
    - [`Resampling.max`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.max)
    - [`Resampling.med`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.med)
    - [`Resampling.min`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.min)
    - [`Resampling.mode`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.mode)
    - [`Resampling.nearest`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.nearest)
    - [`Resampling.q1`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.q1)
    - [`Resampling.q3`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.q3)
    - [`Resampling.rms`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.rms)
    - [`Resampling.sum`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.Resampling.sum)
  - [`TransformDirection`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.TransformDirection)
    - [`TransformDirection.forward`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.TransformDirection.forward)
    - [`TransformDirection.reverse`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.TransformDirection.reverse)
  - [`TransformMethod`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.TransformMethod)
    - [`TransformMethod.affine`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.TransformMethod.affine)
    - [`TransformMethod.gcps`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.TransformMethod.gcps)
    - [`TransformMethod.rpcs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.TransformMethod.rpcs)
  - [`WktVersion`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.WktVersion)
    - [`WktVersion.WKT1`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.WktVersion.WKT1)
    - [`WktVersion.WKT1_ESRI`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.WktVersion.WKT1_ESRI)
    - [`WktVersion.WKT1_GDAL`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.WktVersion.WKT1_GDAL)
    - [`WktVersion.WKT2`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.WktVersion.WKT2)
    - [`WktVersion.WKT2_2015`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.WktVersion.WKT2_2015)
    - [`WktVersion.WKT2_2019`](https://rasterio.readthedocs.io/en/latest/api/rasterio.enums.html#rasterio.enums.WktVersion.WKT2_2019)
- [rasterio.env module](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html)
  - [`Env`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.Env)
    - [`Env.aws_creds_from_context_options()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.Env.aws_creds_from_context_options)
    - [`Env.credentialize()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.Env.credentialize)
    - [`Env.default_options()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.Env.default_options)
    - [`Env.drivers()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.Env.drivers)
    - [`Env.from_defaults()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.Env.from_defaults)
  - [`GDALVersion`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.GDALVersion)
    - [`GDALVersion.at_least()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.GDALVersion.at_least)
    - [`GDALVersion.major`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.GDALVersion.major)
    - [`GDALVersion.minor`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.GDALVersion.minor)
    - [`GDALVersion.parse()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.GDALVersion.parse)
    - [`GDALVersion.patch`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.GDALVersion.patch)
    - [`GDALVersion.runtime()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.GDALVersion.runtime)
  - [`NullContextManager`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.NullContextManager)
  - [`ThreadEnv`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.ThreadEnv)
  - [`defenv()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.defenv)
  - [`delenv()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.delenv)
  - [`ensure_env()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.ensure_env)
  - [`ensure_env_credentialled()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.ensure_env_credentialled)
  - [`ensure_env_with_credentials()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.ensure_env_with_credentials)
  - [`env_ctx_if_needed()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.env_ctx_if_needed)
  - [`getenv()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.getenv)
  - [`hascreds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.hascreds)
  - [`hasenv()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.hasenv)
  - [`require_gdal_version()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.require_gdal_version)
  - [`setenv()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.env.html#rasterio.env.setenv)
- [rasterio.errors module](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html)
  - [`BandOverviewError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.BandOverviewError)
  - [`CRSError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.CRSError)
  - [`DatasetAttributeError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.DatasetAttributeError)
  - [`DatasetIOShapeError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.DatasetIOShapeError)
  - [`DriverCapabilityError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.DriverCapabilityError)
  - [`DriverRegistrationError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.DriverRegistrationError)
  - [`EnvError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.EnvError)
  - [`FileOverwriteError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.FileOverwriteError)
  - [`GDALBehaviorChangeException`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.GDALBehaviorChangeException)
  - [`GDALOptionNotImplementedError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.GDALOptionNotImplementedError)
  - [`GDALVersionError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.GDALVersionError)
  - [`InvalidArrayError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.InvalidArrayError)
  - [`MergeError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.MergeError)
  - [`NodataShadowWarning`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.NodataShadowWarning)
  - [`NotGeoreferencedWarning`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.NotGeoreferencedWarning)
  - [`OpenerRegistrationError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.OpenerRegistrationError)
  - [`OverviewCreationError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.OverviewCreationError)
  - [`PathError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.PathError)
  - [`RPCError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.RPCError)
  - [`RasterBlockError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.RasterBlockError)
  - [`RasterioDeprecationWarning`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.RasterioDeprecationWarning)
  - [`RasterioError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.RasterioError)
  - [`RasterioIOError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.RasterioIOError)
  - [`ResamplingAlgorithmError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.ResamplingAlgorithmError)
  - [`ShapeSkipWarning`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.ShapeSkipWarning)
  - [`StackError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.StackError)
  - [`StatisticsError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.StatisticsError)
  - [`TransformError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.TransformError)
  - [`TransformWarning`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.TransformWarning)
  - [`UnsupportedOperation`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.UnsupportedOperation)
  - [`WarpOperationError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.WarpOperationError)
  - [`WarpOptionsError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.WarpOptionsError)
  - [`WarpedVRTError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.WarpedVRTError)
  - [`WindowError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.WindowError)
  - [`WindowEvaluationError`](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.WindowEvaluationError)
- [rasterio.features module](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html)
  - [`bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html#rasterio.features.bounds)
  - [`dataset_features()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html#rasterio.features.dataset_features)
  - [`geometry_mask()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html#rasterio.features.geometry_mask)
  - [`geometry_window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html#rasterio.features.geometry_window)
  - [`is_valid_geom()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html#rasterio.features.is_valid_geom)
  - [`rasterize()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html#rasterio.features.rasterize)
  - [`shapes()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html#rasterio.features.shapes)
  - [`sieve()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html#rasterio.features.sieve)
- [rasterio.fill module](https://rasterio.readthedocs.io/en/latest/api/rasterio.fill.html)
  - [`fillnodata()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.fill.html#rasterio.fill.fillnodata)
- [rasterio.io module](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html)
  - [`BufferedDatasetWriter`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter)
    - [`BufferedDatasetWriter.block_shapes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.block_shapes)
    - [`BufferedDatasetWriter.block_size()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.block_size)
    - [`BufferedDatasetWriter.block_window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.block_window)
    - [`BufferedDatasetWriter.block_windows()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.block_windows)
    - [`BufferedDatasetWriter.bounds`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.bounds)
    - [`BufferedDatasetWriter.build_overviews()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.build_overviews)
    - [`BufferedDatasetWriter.checksum()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.checksum)
    - [`BufferedDatasetWriter.clear_stats()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.clear_stats)
    - [`BufferedDatasetWriter.close()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.close)
    - [`BufferedDatasetWriter.closed`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.closed)
    - [`BufferedDatasetWriter.colorinterp`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.colorinterp)
    - [`BufferedDatasetWriter.colormap()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.colormap)
    - [`BufferedDatasetWriter.compression`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.compression)
    - [`BufferedDatasetWriter.count`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.count)
    - [`BufferedDatasetWriter.crs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.crs)
    - [`BufferedDatasetWriter.dataset_mask()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.dataset_mask)
    - [`BufferedDatasetWriter.descriptions`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.descriptions)
    - [`BufferedDatasetWriter.driver`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.driver)
    - [`BufferedDatasetWriter.dtypes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.dtypes)
    - [`BufferedDatasetWriter.files`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.files)
    - [`BufferedDatasetWriter.gcps`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.gcps)
    - [`BufferedDatasetWriter.get_gcps()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.get_gcps)
    - [`BufferedDatasetWriter.get_nodatavals()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.get_nodatavals)
    - [`BufferedDatasetWriter.get_tag_item()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.get_tag_item)
    - [`BufferedDatasetWriter.get_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.get_transform)
    - [`BufferedDatasetWriter.height`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.height)
    - [`BufferedDatasetWriter.index()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.index)
    - [`BufferedDatasetWriter.indexes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.indexes)
    - [`BufferedDatasetWriter.interleaving`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.interleaving)
    - [`BufferedDatasetWriter.is_tiled`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.is_tiled)
    - [`BufferedDatasetWriter.lnglat()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.lnglat)
    - [`BufferedDatasetWriter.mask_flag_enums`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.mask_flag_enums)
    - [`BufferedDatasetWriter.meta`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.meta)
    - [`BufferedDatasetWriter.mode`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.mode)
    - [`BufferedDatasetWriter.name`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.name)
    - [`BufferedDatasetWriter.nodata`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.nodata)
    - [`BufferedDatasetWriter.nodatavals`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.nodatavals)
    - [`BufferedDatasetWriter.offsets`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.offsets)
    - [`BufferedDatasetWriter.options`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.options)
    - [`BufferedDatasetWriter.overviews()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.overviews)
    - [`BufferedDatasetWriter.photometric`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.photometric)
    - [`BufferedDatasetWriter.profile`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.profile)
    - [`BufferedDatasetWriter.read()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.read)
    - [`BufferedDatasetWriter.read_crs()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.read_crs)
    - [`BufferedDatasetWriter.read_masks()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.read_masks)
    - [`BufferedDatasetWriter.read_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.read_transform)
    - [`BufferedDatasetWriter.res`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.res)
    - [`BufferedDatasetWriter.rpcs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.rpcs)
    - [`BufferedDatasetWriter.sample()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.sample)
    - [`BufferedDatasetWriter.scales`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.scales)
    - [`BufferedDatasetWriter.set_band_description()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.set_band_description)
    - [`BufferedDatasetWriter.set_band_unit()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.set_band_unit)
    - [`BufferedDatasetWriter.shape`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.shape)
    - [`BufferedDatasetWriter.start()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.start)
    - [`BufferedDatasetWriter.statistics()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.statistics)
    - [`BufferedDatasetWriter.stats()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.stats)
    - [`BufferedDatasetWriter.stop()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.stop)
    - [`BufferedDatasetWriter.subdatasets`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.subdatasets)
    - [`BufferedDatasetWriter.tag_namespaces()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.tag_namespaces)
    - [`BufferedDatasetWriter.tags()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.tags)
    - [`BufferedDatasetWriter.transform`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.transform)
    - [`BufferedDatasetWriter.units`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.units)
    - [`BufferedDatasetWriter.update_stats()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.update_stats)
    - [`BufferedDatasetWriter.update_tags()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.update_tags)
    - [`BufferedDatasetWriter.width`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.width)
    - [`BufferedDatasetWriter.window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.window)
    - [`BufferedDatasetWriter.window_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.window_bounds)
    - [`BufferedDatasetWriter.window_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.window_transform)
    - [`BufferedDatasetWriter.write()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.write)
    - [`BufferedDatasetWriter.write_band()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.write_band)
    - [`BufferedDatasetWriter.write_colormap()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.write_colormap)
    - [`BufferedDatasetWriter.write_mask()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.write_mask)
    - [`BufferedDatasetWriter.write_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.write_transform)
    - [`BufferedDatasetWriter.xy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.BufferedDatasetWriter.xy)
  - [`DatasetReader`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader)
    - [`DatasetReader.block_shapes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.block_shapes)
    - [`DatasetReader.block_size()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.block_size)
    - [`DatasetReader.block_window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.block_window)
    - [`DatasetReader.block_windows()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.block_windows)
    - [`DatasetReader.bounds`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.bounds)
    - [`DatasetReader.checksum()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.checksum)
    - [`DatasetReader.close()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.close)
    - [`DatasetReader.closed`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.closed)
    - [`DatasetReader.colorinterp`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.colorinterp)
    - [`DatasetReader.colormap()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.colormap)
    - [`DatasetReader.compression`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.compression)
    - [`DatasetReader.count`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.count)
    - [`DatasetReader.crs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.crs)
    - [`DatasetReader.dataset_mask()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.dataset_mask)
    - [`DatasetReader.descriptions`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.descriptions)
    - [`DatasetReader.driver`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.driver)
    - [`DatasetReader.dtypes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.dtypes)
    - [`DatasetReader.files`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.files)
    - [`DatasetReader.gcps`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.gcps)
    - [`DatasetReader.get_gcps()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.get_gcps)
    - [`DatasetReader.get_nodatavals()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.get_nodatavals)
    - [`DatasetReader.get_tag_item()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.get_tag_item)
    - [`DatasetReader.get_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.get_transform)
    - [`DatasetReader.height`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.height)
    - [`DatasetReader.index()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.index)
    - [`DatasetReader.indexes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.indexes)
    - [`DatasetReader.interleaving`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.interleaving)
    - [`DatasetReader.is_tiled`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.is_tiled)
    - [`DatasetReader.lnglat()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.lnglat)
    - [`DatasetReader.mask_flag_enums`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.mask_flag_enums)
    - [`DatasetReader.meta`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.meta)
    - [`DatasetReader.mode`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.mode)
    - [`DatasetReader.name`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.name)
    - [`DatasetReader.nodata`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.nodata)
    - [`DatasetReader.nodatavals`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.nodatavals)
    - [`DatasetReader.offsets`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.offsets)
    - [`DatasetReader.options`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.options)
    - [`DatasetReader.overviews()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.overviews)
    - [`DatasetReader.photometric`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.photometric)
    - [`DatasetReader.profile`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.profile)
    - [`DatasetReader.read()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.read)
    - [`DatasetReader.read_crs()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.read_crs)
    - [`DatasetReader.read_masks()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.read_masks)
    - [`DatasetReader.read_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.read_transform)
    - [`DatasetReader.res`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.res)
    - [`DatasetReader.rpcs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.rpcs)
    - [`DatasetReader.sample()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.sample)
    - [`DatasetReader.scales`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.scales)
    - [`DatasetReader.shape`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.shape)
    - [`DatasetReader.start()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.start)
    - [`DatasetReader.statistics()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.statistics)
    - [`DatasetReader.stats()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.stats)
    - [`DatasetReader.stop()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.stop)
    - [`DatasetReader.subdatasets`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.subdatasets)
    - [`DatasetReader.tag_namespaces()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.tag_namespaces)
    - [`DatasetReader.tags()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.tags)
    - [`DatasetReader.transform`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.transform)
    - [`DatasetReader.units`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.units)
    - [`DatasetReader.width`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.width)
    - [`DatasetReader.window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.window)
    - [`DatasetReader.window_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.window_bounds)
    - [`DatasetReader.window_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.window_transform)
    - [`DatasetReader.write_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.write_transform)
    - [`DatasetReader.xy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader.xy)
  - [`DatasetWriter`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter)
    - [`DatasetWriter.block_shapes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.block_shapes)
    - [`DatasetWriter.block_size()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.block_size)
    - [`DatasetWriter.block_window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.block_window)
    - [`DatasetWriter.block_windows()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.block_windows)
    - [`DatasetWriter.bounds`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.bounds)
    - [`DatasetWriter.build_overviews()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.build_overviews)
    - [`DatasetWriter.checksum()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.checksum)
    - [`DatasetWriter.clear_stats()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.clear_stats)
    - [`DatasetWriter.close()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.close)
    - [`DatasetWriter.closed`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.closed)
    - [`DatasetWriter.colorinterp`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.colorinterp)
    - [`DatasetWriter.colormap()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.colormap)
    - [`DatasetWriter.compression`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.compression)
    - [`DatasetWriter.count`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.count)
    - [`DatasetWriter.crs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.crs)
    - [`DatasetWriter.dataset_mask()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.dataset_mask)
    - [`DatasetWriter.descriptions`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.descriptions)
    - [`DatasetWriter.driver`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.driver)
    - [`DatasetWriter.dtypes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.dtypes)
    - [`DatasetWriter.files`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.files)
    - [`DatasetWriter.gcps`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.gcps)
    - [`DatasetWriter.get_gcps()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.get_gcps)
    - [`DatasetWriter.get_nodatavals()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.get_nodatavals)
    - [`DatasetWriter.get_tag_item()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.get_tag_item)
    - [`DatasetWriter.get_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.get_transform)
    - [`DatasetWriter.height`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.height)
    - [`DatasetWriter.index()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.index)
    - [`DatasetWriter.indexes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.indexes)
    - [`DatasetWriter.interleaving`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.interleaving)
    - [`DatasetWriter.is_tiled`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.is_tiled)
    - [`DatasetWriter.lnglat()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.lnglat)
    - [`DatasetWriter.mask_flag_enums`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.mask_flag_enums)
    - [`DatasetWriter.meta`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.meta)
    - [`DatasetWriter.mode`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.mode)
    - [`DatasetWriter.name`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.name)
    - [`DatasetWriter.nodata`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.nodata)
    - [`DatasetWriter.nodatavals`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.nodatavals)
    - [`DatasetWriter.offsets`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.offsets)
    - [`DatasetWriter.options`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.options)
    - [`DatasetWriter.overviews()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.overviews)
    - [`DatasetWriter.photometric`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.photometric)
    - [`DatasetWriter.profile`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.profile)
    - [`DatasetWriter.read()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.read)
    - [`DatasetWriter.read_crs()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.read_crs)
    - [`DatasetWriter.read_masks()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.read_masks)
    - [`DatasetWriter.read_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.read_transform)
    - [`DatasetWriter.res`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.res)
    - [`DatasetWriter.rpcs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.rpcs)
    - [`DatasetWriter.sample()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.sample)
    - [`DatasetWriter.scales`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.scales)
    - [`DatasetWriter.set_band_description()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.set_band_description)
    - [`DatasetWriter.set_band_unit()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.set_band_unit)
    - [`DatasetWriter.shape`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.shape)
    - [`DatasetWriter.start()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.start)
    - [`DatasetWriter.statistics()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.statistics)
    - [`DatasetWriter.stats()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.stats)
    - [`DatasetWriter.stop()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.stop)
    - [`DatasetWriter.subdatasets`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.subdatasets)
    - [`DatasetWriter.tag_namespaces()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.tag_namespaces)
    - [`DatasetWriter.tags()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.tags)
    - [`DatasetWriter.transform`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.transform)
    - [`DatasetWriter.units`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.units)
    - [`DatasetWriter.update_stats()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.update_stats)
    - [`DatasetWriter.update_tags()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.update_tags)
    - [`DatasetWriter.width`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.width)
    - [`DatasetWriter.window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.window)
    - [`DatasetWriter.window_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.window_bounds)
    - [`DatasetWriter.window_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.window_transform)
    - [`DatasetWriter.write()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.write)
    - [`DatasetWriter.write_band()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.write_band)
    - [`DatasetWriter.write_colormap()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.write_colormap)
    - [`DatasetWriter.write_mask()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.write_mask)
    - [`DatasetWriter.write_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.write_transform)
    - [`DatasetWriter.xy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter.xy)
  - [`FilePath`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.FilePath)
  - [`MemoryFile`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile)
    - [`MemoryFile.close()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile.close)
    - [`MemoryFile.closed`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile.closed)
    - [`MemoryFile.exists()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile.exists)
    - [`MemoryFile.getbuffer()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile.getbuffer)
    - [`MemoryFile.open()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile.open)
    - [`MemoryFile.read()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile.read)
    - [`MemoryFile.seek()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile.seek)
    - [`MemoryFile.tell()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile.tell)
    - [`MemoryFile.write()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile.write)
  - [`ZipMemoryFile`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile)
    - [`ZipMemoryFile.close()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile.close)
    - [`ZipMemoryFile.closed`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile.closed)
    - [`ZipMemoryFile.exists()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile.exists)
    - [`ZipMemoryFile.getbuffer()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile.getbuffer)
    - [`ZipMemoryFile.open()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile.open)
    - [`ZipMemoryFile.read()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile.read)
    - [`ZipMemoryFile.seek()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile.seek)
    - [`ZipMemoryFile.tell()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile.tell)
    - [`ZipMemoryFile.write()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.ZipMemoryFile.write)
  - [`get_writer_for_driver()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.get_writer_for_driver)
  - [`get_writer_for_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.get_writer_for_path)
- [rasterio.mask module](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html)
  - [`mask()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html#rasterio.mask.mask)
  - [`raster_geometry_mask()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html#rasterio.mask.raster_geometry_mask)
- [rasterio.merge module](https://rasterio.readthedocs.io/en/latest/api/rasterio.merge.html)
  - [`copy_count()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.merge.html#rasterio.merge.copy_count)
  - [`copy_first()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.merge.html#rasterio.merge.copy_first)
  - [`copy_last()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.merge.html#rasterio.merge.copy_last)
  - [`copy_max()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.merge.html#rasterio.merge.copy_max)
  - [`copy_min()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.merge.html#rasterio.merge.copy_min)
  - [`copy_sum()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.merge.html#rasterio.merge.copy_sum)
  - [`merge()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.merge.html#rasterio.merge.merge)
- [rasterio.plot module](https://rasterio.readthedocs.io/en/latest/api/rasterio.plot.html)
  - [`adjust_band()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.plot.html#rasterio.plot.adjust_band)
  - [`contrast_strech()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.plot.html#rasterio.plot.contrast_strech)
  - [`get_plt()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.plot.html#rasterio.plot.get_plt)
  - [`plotting_extent()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.plot.html#rasterio.plot.plotting_extent)
  - [`reshape_as_image()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.plot.html#rasterio.plot.reshape_as_image)
  - [`reshape_as_raster()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.plot.html#rasterio.plot.reshape_as_raster)
  - [`show()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.plot.html#rasterio.plot.show)
  - [`show_hist()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.plot.html#rasterio.plot.show_hist)
- [rasterio.profiles module](https://rasterio.readthedocs.io/en/latest/api/rasterio.profiles.html)
  - [`DefaultGTiffProfile`](https://rasterio.readthedocs.io/en/latest/api/rasterio.profiles.html#rasterio.profiles.DefaultGTiffProfile)
    - [`DefaultGTiffProfile.defaults`](https://rasterio.readthedocs.io/en/latest/api/rasterio.profiles.html#rasterio.profiles.DefaultGTiffProfile.defaults)
  - [`Profile`](https://rasterio.readthedocs.io/en/latest/api/rasterio.profiles.html#rasterio.profiles.Profile)
    - [`Profile.defaults`](https://rasterio.readthedocs.io/en/latest/api/rasterio.profiles.html#rasterio.profiles.Profile.defaults)
- [rasterio.rpc module](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html)
  - [`RPC`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC)
    - [`RPC.err_bias`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.err_bias)
    - [`RPC.err_rand`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.err_rand)
    - [`RPC.from_gdal()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.from_gdal)
    - [`RPC.height_off`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.height_off)
    - [`RPC.height_scale`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.height_scale)
    - [`RPC.lat_off`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.lat_off)
    - [`RPC.lat_scale`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.lat_scale)
    - [`RPC.line_den_coeff`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.line_den_coeff)
    - [`RPC.line_num_coeff`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.line_num_coeff)
    - [`RPC.line_off`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.line_off)
    - [`RPC.line_scale`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.line_scale)
    - [`RPC.long_off`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.long_off)
    - [`RPC.long_scale`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.long_scale)
    - [`RPC.samp_den_coeff`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.samp_den_coeff)
    - [`RPC.samp_num_coeff`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.samp_num_coeff)
    - [`RPC.samp_off`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.samp_off)
    - [`RPC.samp_scale`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.samp_scale)
    - [`RPC.to_dict()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.to_dict)
    - [`RPC.to_gdal()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.rpc.html#rasterio.rpc.RPC.to_gdal)
- [rasterio.sample module](https://rasterio.readthedocs.io/en/latest/api/rasterio.sample.html)
  - [`sample_gen()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.sample.html#rasterio.sample.sample_gen)
  - [`sort_xy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.sample.html#rasterio.sample.sort_xy)
- [rasterio.session module](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html)
  - [`AWSSession`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AWSSession)
    - [`AWSSession.aws_or_dummy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AWSSession.aws_or_dummy)
    - [`AWSSession.cls_from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AWSSession.cls_from_path)
    - [`AWSSession.credentials`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AWSSession.credentials)
    - [`AWSSession.from_environ()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AWSSession.from_environ)
    - [`AWSSession.from_foreign_session()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AWSSession.from_foreign_session)
    - [`AWSSession.from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AWSSession.from_path)
    - [`AWSSession.get_credential_options()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AWSSession.get_credential_options)
    - [`AWSSession.hascreds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AWSSession.hascreds)
  - [`AzureSession`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AzureSession)
    - [`AzureSession.aws_or_dummy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AzureSession.aws_or_dummy)
    - [`AzureSession.cls_from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AzureSession.cls_from_path)
    - [`AzureSession.credentials`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AzureSession.credentials)
    - [`AzureSession.from_environ()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AzureSession.from_environ)
    - [`AzureSession.from_foreign_session()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AzureSession.from_foreign_session)
    - [`AzureSession.from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AzureSession.from_path)
    - [`AzureSession.get_credential_options()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AzureSession.get_credential_options)
    - [`AzureSession.hascreds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.AzureSession.hascreds)
  - [`DummySession`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.DummySession)
    - [`DummySession.credentials`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.DummySession.credentials)
    - [`DummySession.aws_or_dummy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.DummySession.aws_or_dummy)
    - [`DummySession.cls_from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.DummySession.cls_from_path)
    - [`DummySession.from_environ()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.DummySession.from_environ)
    - [`DummySession.from_foreign_session()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.DummySession.from_foreign_session)
    - [`DummySession.from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.DummySession.from_path)
    - [`DummySession.get_credential_options()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.DummySession.get_credential_options)
    - [`DummySession.hascreds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.DummySession.hascreds)
  - [`GSSession`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.GSSession)
    - [`GSSession.aws_or_dummy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.GSSession.aws_or_dummy)
    - [`GSSession.cls_from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.GSSession.cls_from_path)
    - [`GSSession.credentials`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.GSSession.credentials)
    - [`GSSession.from_environ()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.GSSession.from_environ)
    - [`GSSession.from_foreign_session()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.GSSession.from_foreign_session)
    - [`GSSession.from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.GSSession.from_path)
    - [`GSSession.get_credential_options()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.GSSession.get_credential_options)
    - [`GSSession.hascreds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.GSSession.hascreds)
  - [`OSSSession`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.OSSSession)
    - [`OSSSession.aws_or_dummy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.OSSSession.aws_or_dummy)
    - [`OSSSession.cls_from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.OSSSession.cls_from_path)
    - [`OSSSession.credentials`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.OSSSession.credentials)
    - [`OSSSession.from_environ()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.OSSSession.from_environ)
    - [`OSSSession.from_foreign_session()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.OSSSession.from_foreign_session)
    - [`OSSSession.from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.OSSSession.from_path)
    - [`OSSSession.get_credential_options()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.OSSSession.get_credential_options)
    - [`OSSSession.hascreds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.OSSSession.hascreds)
  - [`Session`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.Session)
    - [`Session.credentials`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.Session.credentials)
    - [`Session.aws_or_dummy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.Session.aws_or_dummy)
    - [`Session.cls_from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.Session.cls_from_path)
    - [`Session.from_environ()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.Session.from_environ)
    - [`Session.from_foreign_session()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.Session.from_foreign_session)
    - [`Session.from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.Session.from_path)
    - [`Session.get_credential_options()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.Session.get_credential_options)
    - [`Session.hascreds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.Session.hascreds)
  - [`SwiftSession`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.SwiftSession)
    - [`SwiftSession.aws_or_dummy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.SwiftSession.aws_or_dummy)
    - [`SwiftSession.cls_from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.SwiftSession.cls_from_path)
    - [`SwiftSession.credentials`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.SwiftSession.credentials)
    - [`SwiftSession.from_environ()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.SwiftSession.from_environ)
    - [`SwiftSession.from_foreign_session()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.SwiftSession.from_foreign_session)
    - [`SwiftSession.from_path()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.SwiftSession.from_path)
    - [`SwiftSession.get_credential_options()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.SwiftSession.get_credential_options)
    - [`SwiftSession.hascreds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.SwiftSession.hascreds)
  - [`parse_bool()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.session.html#rasterio.session.parse_bool)
- [rasterio.shutil module](https://rasterio.readthedocs.io/en/latest/api/rasterio.shutil.html)
  - [`copy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.shutil.html#rasterio.shutil.copy)
  - [`copyfiles()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.shutil.html#rasterio.shutil.copyfiles)
  - [`delete()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.shutil.html#rasterio.shutil.delete)
  - [`exists()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.shutil.html#rasterio.shutil.exists)
- [rasterio.stack module](https://rasterio.readthedocs.io/en/latest/api/rasterio.stack.html)
  - [`stack()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.stack.html#rasterio.stack.stack)
- [rasterio.tools module](https://rasterio.readthedocs.io/en/latest/api/rasterio.tools.html)
  - [`JSONSequenceTool`](https://rasterio.readthedocs.io/en/latest/api/rasterio.tools.html#rasterio.tools.JSONSequenceTool)
- [rasterio.transform module](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html)
  - [`AffineTransformer`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.AffineTransformer)
  - [`GCPTransformer`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.GCPTransformer)
  - [`GDALTransformerBase`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.GDALTransformerBase)
    - [`GDALTransformerBase.close()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.GDALTransformerBase.close)
  - [`RPCTransformer`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.RPCTransformer)
  - [`TransformMethodsMixin`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.TransformMethodsMixin)
    - [`TransformMethodsMixin.index()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.TransformMethodsMixin.index)
    - [`TransformMethodsMixin.xy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.TransformMethodsMixin.xy)
  - [`TransformerBase`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.TransformerBase)
    - [`TransformerBase.rowcol()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.TransformerBase.rowcol)
    - [`TransformerBase.xy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.TransformerBase.xy)
  - [`array_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.array_bounds)
  - [`from_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.from_bounds)
  - [`from_gcps()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.from_gcps)
  - [`from_origin()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.from_origin)
  - [`get_transformer()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.get_transformer)
  - [`guard_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.guard_transform)
  - [`rowcol()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.rowcol)
  - [`tastes_like_gdal()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.tastes_like_gdal)
  - [`xy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.transform.html#rasterio.transform.xy)
- [rasterio.vrt module](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html)
  - [`WarpedVRT`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT)
    - [`WarpedVRT.src_dataset`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.src_dataset)
    - [`WarpedVRT.resampling`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.resampling)
    - [`WarpedVRT.tolerance`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.tolerance)
    - [`WarpedVRT.src_nodata`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.src_nodata)
    - [`WarpedVRT.dst_nodata`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.dst_nodata)
    - [`WarpedVRT.working_dtype`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.working_dtype)
    - [`WarpedVRT.warp_extras`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.warp_extras)
    - [`WarpedVRT.block_shapes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.block_shapes)
    - [`WarpedVRT.block_size()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.block_size)
    - [`WarpedVRT.block_window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.block_window)
    - [`WarpedVRT.block_windows()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.block_windows)
    - [`WarpedVRT.bounds`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.bounds)
    - [`WarpedVRT.checksum()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.checksum)
    - [`WarpedVRT.close()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.close)
    - [`WarpedVRT.closed`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.closed)
    - [`WarpedVRT.colorinterp`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.colorinterp)
    - [`WarpedVRT.colormap()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.colormap)
    - [`WarpedVRT.compression`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.compression)
    - [`WarpedVRT.count`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.count)
    - [`WarpedVRT.crs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.crs)
    - [`WarpedVRT.dataset_mask()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.dataset_mask)
    - [`WarpedVRT.descriptions`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.descriptions)
    - [`WarpedVRT.driver`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.driver)
    - [`WarpedVRT.dtypes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.dtypes)
    - [`WarpedVRT.files`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.files)
    - [`WarpedVRT.gcps`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.gcps)
    - [`WarpedVRT.get_gcps()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.get_gcps)
    - [`WarpedVRT.get_nodatavals()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.get_nodatavals)
    - [`WarpedVRT.get_tag_item()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.get_tag_item)
    - [`WarpedVRT.get_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.get_transform)
    - [`WarpedVRT.height`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.height)
    - [`WarpedVRT.index()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.index)
    - [`WarpedVRT.indexes`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.indexes)
    - [`WarpedVRT.interleaving`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.interleaving)
    - [`WarpedVRT.is_tiled`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.is_tiled)
    - [`WarpedVRT.lnglat()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.lnglat)
    - [`WarpedVRT.mask_flag_enums`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.mask_flag_enums)
    - [`WarpedVRT.meta`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.meta)
    - [`WarpedVRT.mode`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.mode)
    - [`WarpedVRT.name`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.name)
    - [`WarpedVRT.nodata`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.nodata)
    - [`WarpedVRT.nodatavals`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.nodatavals)
    - [`WarpedVRT.offsets`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.offsets)
    - [`WarpedVRT.options`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.options)
    - [`WarpedVRT.overviews()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.overviews)
    - [`WarpedVRT.photometric`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.photometric)
    - [`WarpedVRT.profile`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.profile)
    - [`WarpedVRT.read()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.read)
    - [`WarpedVRT.read_crs()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.read_crs)
    - [`WarpedVRT.read_masks()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.read_masks)
    - [`WarpedVRT.read_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.read_transform)
    - [`WarpedVRT.res`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.res)
    - [`WarpedVRT.rpcs`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.rpcs)
    - [`WarpedVRT.sample()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.sample)
    - [`WarpedVRT.scales`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.scales)
    - [`WarpedVRT.shape`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.shape)
    - [`WarpedVRT.start()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.start)
    - [`WarpedVRT.statistics()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.statistics)
    - [`WarpedVRT.stats()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.stats)
    - [`WarpedVRT.stop()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.stop)
    - [`WarpedVRT.subdatasets`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.subdatasets)
    - [`WarpedVRT.tag_namespaces()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.tag_namespaces)
    - [`WarpedVRT.tags()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.tags)
    - [`WarpedVRT.transform`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.transform)
    - [`WarpedVRT.units`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.units)
    - [`WarpedVRT.width`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.width)
    - [`WarpedVRT.window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.window)
    - [`WarpedVRT.window_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.window_bounds)
    - [`WarpedVRT.window_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.window_transform)
    - [`WarpedVRT.write_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.write_transform)
    - [`WarpedVRT.xy()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.vrt.html#rasterio.vrt.WarpedVRT.xy)
- [rasterio.warp module](https://rasterio.readthedocs.io/en/latest/api/rasterio.warp.html)
  - [`aligned_target()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.warp.html#rasterio.warp.aligned_target)
  - [`calculate_default_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.warp.html#rasterio.warp.calculate_default_transform)
  - [`reproject()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.warp.html#rasterio.warp.reproject)
  - [`transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.warp.html#rasterio.warp.transform)
  - [`transform_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.warp.html#rasterio.warp.transform_bounds)
  - [`transform_geom()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.warp.html#rasterio.warp.transform_geom)
- [rasterio.windows module](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html)
  - [`Window`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window)
    - [`Window.col_off`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.col_off)
    - [`Window.crop()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.crop)
    - [`Window.flatten()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.flatten)
    - [`Window.from_slices()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.from_slices)
    - [`Window.height`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.height)
    - [`Window.intersection()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.intersection)
    - [`Window.round()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.round)
    - [`Window.round_lengths()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.round_lengths)
    - [`Window.round_offsets()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.round_offsets)
    - [`Window.round_shape()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.round_shape)
    - [`Window.row_off`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.row_off)
    - [`Window.todict()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.todict)
    - [`Window.toranges()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.toranges)
    - [`Window.toslices()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.toslices)
    - [`Window.width`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.Window.width)
  - [`WindowMethodsMixin`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.WindowMethodsMixin)
    - [`WindowMethodsMixin.window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.WindowMethodsMixin.window)
    - [`WindowMethodsMixin.window_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.WindowMethodsMixin.window_bounds)
    - [`WindowMethodsMixin.window_transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.WindowMethodsMixin.window_transform)
  - [`bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.bounds)
  - [`crop()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.crop)
  - [`evaluate()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.evaluate)
  - [`from_bounds()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.from_bounds)
  - [`get_data_window()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.get_data_window)
  - [`intersect()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.intersect)
  - [`intersection()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.intersection)
  - [`iter_args()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.iter_args)
  - [`round_window_to_full_blocks()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.round_window_to_full_blocks)
  - [`shape()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.shape)
  - [`subdivide()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.subdivide)
  - [`toranges()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.toranges)
  - [`transform()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.transform)
  - [`union()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.union)
  - [`validate_length_value()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.validate_length_value)
  - [`window_index()`](https://rasterio.readthedocs.io/en/latest/api/rasterio.windows.html#rasterio.windows.window_index)

## Module contents [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html\#module-rasterio "Link to this heading")

Rasterio

_class_ rasterio.Band( _ds_, _bidx_, _dtype_, _shape_) [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html#rasterio.Band "Link to this definition")

Bases: [`tuple`](https://docs.python.org/3/library/stdtypes.html#tuple "(in Python v3.14)")

Band(s) of a Dataset.

Parameters:

- **ds** ( _dataset object_) – An opened rasterio dataset object.

- **bidx** ( [_int_](https://docs.python.org/3/library/functions.html#int "(in Python v3.14)") _or_ _sequence_ _of_ _ints_) – Band number(s), index starting at 1.

- **dtype** ( [_str_](https://docs.python.org/3/library/stdtypes.html#str "(in Python v3.14)")) – rasterio data type of the data.

- **shape** ( [_tuple_](https://docs.python.org/3/library/stdtypes.html#tuple "(in Python v3.14)")) – Width, height of band.


bidx [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html#rasterio.Band.bidx "Link to this definition")

Alias for field number 1

ds [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html#rasterio.Band.ds "Link to this definition")

Alias for field number 0

dtype [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html#rasterio.Band.dtype "Link to this definition")

Alias for field number 2

shape [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html#rasterio.Band.shape "Link to this definition")

Alias for field number 3

rasterio.band( _ds_, _bidx_) [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html#rasterio.band "Link to this definition")

A dataset and one or more of its bands

Parameters:

- **ds** ( _dataset object_) – An opened rasterio dataset object.

- **bidx** ( [_int_](https://docs.python.org/3/library/functions.html#int "(in Python v3.14)") _or_ _sequence_ _of_ _ints_) – Band number(s), index starting at 1.


Return type:

[Band](https://rasterio.readthedocs.io/en/latest/api/rasterio.html#rasterio.Band "rasterio.Band")

rasterio.open( _fp_, _mode='r'_, _driver=None_, _width=None_, _height=None_, _count=None_, _crs=None_, _transform=None_, _dtype=None_, _nodata=None_, _sharing=False_, _thread\_safe=False_, _opener=None_, _\*\*kwargs_) [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html#rasterio.open "Link to this definition")

Open a dataset for reading or writing.

The dataset may be located in a local file, in a resource located by
a URL, or contained within a stream of bytes. This function accepts
different types of fp parameters. However, it is almost always best
to pass a string that has a dataset name as its value. These are
passed directly to GDAL protocol and format handlers. A path to
a zipfile is more efficiently used by GDAL than a Python ZipFile
object, for example.

In read (‘r’) or read/write (‘r+’) mode, no keyword arguments are
required: these attributes are supplied by the opened dataset.

In write (‘w’ or ‘w+’) mode, the driver, width, height, count, and
dtype keywords are strictly required.

Parameters:

- **fp** ( [_str_](https://docs.python.org/3/library/stdtypes.html#str "(in Python v3.14)") _,_ [_os.PathLike_](https://docs.python.org/3/library/os.html#os.PathLike "(in Python v3.14)") _,_ _file-like_ _, or_ [_rasterio.io.MemoryFile_](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.MemoryFile "rasterio.io.MemoryFile")) – A filename or URL, a file object opened in binary (‘rb’) mode,
a Path object, or one of the rasterio classes that provides the
dataset-opening interface (has an open method that returns
a dataset). Use a string when possible: GDAL can more
efficiently access a dataset if it opens it natively.

- **mode** ( [_str_](https://docs.python.org/3/library/stdtypes.html#str "(in Python v3.14)") _,_ _optional_) – ‘r’ (read, the default), ‘r+’ (read/write), ‘w’ (write), or
‘w+’ (write/read).

- **driver** ( [_str_](https://docs.python.org/3/library/stdtypes.html#str "(in Python v3.14)") _,_ _optional_) – A short format driver name (e.g. “GTiff” or “JPEG”) or a list of
such names (see GDAL docs at
[https://gdal.org/drivers/raster/index.html](https://gdal.org/drivers/raster/index.html)). In ‘w’ or ‘w+’ modes
a single name is required. In ‘r’ or ‘r+’ modes the driver can
usually be omitted. Registered drivers will be tried
sequentially until a match is found. When multiple drivers are
available for a format such as JPEG2000, one of them can be
selected by using this keyword argument.

- **width** ( [_int_](https://docs.python.org/3/library/functions.html#int "(in Python v3.14)") _,_ _optional_) – The number of columns of the raster dataset. Required in ‘w’ or
‘w+’ modes, it is ignored in ‘r’ or ‘r+’ modes.

- **height** ( [_int_](https://docs.python.org/3/library/functions.html#int "(in Python v3.14)") _,_ _optional_) – The number of rows of the raster dataset. Required in ‘w’ or
‘w+’ modes, it is ignored in ‘r’ or ‘r+’ modes.

- **count** ( [_int_](https://docs.python.org/3/library/functions.html#int "(in Python v3.14)") _,_ _optional_) – The count of dataset bands. Required in ‘w’ or ‘w+’ modes, it is
ignored in ‘r’ or ‘r+’ modes.

- **crs** ( [_str_](https://docs.python.org/3/library/stdtypes.html#str "(in Python v3.14)") _,_ [_dict_](https://docs.python.org/3/library/stdtypes.html#dict "(in Python v3.14)") _, or_ [_CRS_](https://rasterio.readthedocs.io/en/latest/api/rasterio.crs.html#rasterio.crs.CRS "rasterio.crs.CRS") _,_ _optional_) – The coordinate reference system. Required in ‘w’ or ‘w+’ modes,
it is ignored in ‘r’ or ‘r+’ modes.

- **transform** ( _affine.Affine_ _,_ _optional_) – Affine transformation mapping the pixel space to geographic
space. Required in ‘w’ or ‘w+’ modes, it is ignored in ‘r’ or
‘r+’ modes.

- **dtype** ( [_str_](https://docs.python.org/3/library/stdtypes.html#str "(in Python v3.14)") _or_ [_numpy.dtype_](https://numpy.org/doc/stable/reference/generated/numpy.dtype.html#numpy.dtype "(in NumPy v2.4)") _,_ _optional_) – The data type for bands. For example: ‘uint8’ or
rasterio.uint16. Required in ‘w’ or ‘w+’ modes, it is
ignored in ‘r’ or ‘r+’ modes.

- **nodata** ( [_int_](https://docs.python.org/3/library/functions.html#int "(in Python v3.14)") _,_ [_float_](https://docs.python.org/3/library/functions.html#float "(in Python v3.14)") _, or_ _nan_ _,_ _optional_) – Defines the pixel value to be interpreted as not valid data.
Required in ‘w’ or ‘w+’ modes, it is ignored in ‘r’ or ‘r+’
modes.

- **sharing** ( [_bool_](https://docs.python.org/3/library/functions.html#bool "(in Python v3.14)") _,_ _optional_) – To reduce overhead and prevent programs from running out of file
descriptors, rasterio maintains a pool of shared low level
dataset handles. If True this function will use a shared
handle if one is available. Multithreaded programs must avoid
sharing and should set _sharing_ to False.

- **thread\_safe** ( [_bool_](https://docs.python.org/3/library/functions.html#bool "(in Python v3.14)") _,_ _optional_) – Open GDAL dataset in [thread safe mode](https://gdal.org/en/stable/user/multithreading.html).
For multithreaded read-only GDAL dataset operations (e.g. `GDAL_NUM_THREADS`, [LIBERTIFF driver](https://gdal.org/en/stable/drivers/raster/libertiff.html#open-options)).
Requires rasterio 1.5+ & GDAL 3.10+.

- **opener** ( _callable_ _,_ _optional_) – A custom dataset opener which can serve GDAL’s virtual
filesystem machinery via Python file-like objects. The
underlying file-like object is obtained by calling _opener_ with
( _fp_, _mode_) or ( _fp_, _mode_ \+ ‘b’) depending on the format
driver’s native mode. _opener_ must return a Python file-like
object that provides read, seek, tell, and close methods. Note:
only one opener at a time per fp, mode pair is allowed.

- **kwargs** ( _optional_) – These are passed to format drivers as directives for creating or
interpreting datasets. For example: in ‘w’ or ‘w+’ modes
a tiled=True keyword argument will direct the GeoTIFF format
driver to create a tiled, rather than striped, TIFF.


Returns:

- [`rasterio.io.DatasetReader`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetReader "rasterio.io.DatasetReader") – If mode is ‘r’.

- [`rasterio.io.DatasetWriter`](https://rasterio.readthedocs.io/en/latest/api/rasterio.io.html#rasterio.io.DatasetWriter "rasterio.io.DatasetWriter") – If mode is ‘r+’, ‘w’, or ‘w+’.


Raises:

- [**TypeError**](https://docs.python.org/3/library/exceptions.html#TypeError "(in Python v3.14)") – If arguments are of the wrong Python type.

- [**rasterio.errors.RasterioIOError**](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.RasterioIOError "rasterio.errors.RasterioIOError") – If the dataset can not be opened. Such as when there is no
dataset with the given name.

- [**rasterio.errors.DriverCapabilityError**](https://rasterio.readthedocs.io/en/latest/api/rasterio.errors.html#rasterio.errors.DriverCapabilityError "rasterio.errors.DriverCapabilityError") – If the detected format driver does not support the requested
opening mode.


Notes

If _fp_ is a is a file-like object, its entire contents will be
read into a MemoryFile instance. It will almost always be better
to use a path or URL, or the _opener_ keyword argument.

Examples

To open a local GeoTIFF dataset for reading using standard driver
discovery and no directives:

```
>>> import rasterio
>>> with rasterio.open("example.tif") as dataset:
...     print(dataset.profile)
```

To open a local JPEG2000 dataset using only the JP2OpenJPEG driver:

```
>>> with rasterio.open("example.jp2", driver="JP2OpenJPEG") as dataset:
...     print(dataset.profile)
```

To create a new 8-band, 16-bit unsigned, tiled, and LZW-compressed
GeoTIFF with a global extent and 0.5 degree resolution:

```
>>> from rasterio.transform import from_origin
>>> with rasterio.open(
...     "example.tif",
...     "w",
...     driver="GTiff",
...     dtype="uint16",
...     width=720,
...     height=360,
...     count=8,
...     crs="EPSG:4326",
...     transform=from_origin(-180.0, 90.0, 0.5, 0.5),
...     nodata=0,
...     tiled=True,
...     compress="lzw",
... ) as dataset:
...     dataset.write(...)
```

rasterio.pad( _array_, _transform_, _pad\_width_, _mode=None_, _\*\*kwargs_) [](https://rasterio.readthedocs.io/en/latest/api/rasterio.html#rasterio.pad "Link to this definition")

pad array and adjust affine transform matrix.

Parameters:

- **array** ( [_numpy.ndarray_](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray "(in NumPy v2.4)")) – Numpy ndarray, for best results a 2D array

- **transform** ( _Affine transform_) – transform object mapping pixel space to coordinates

- **pad\_width** ( [_int_](https://docs.python.org/3/library/functions.html#int "(in Python v3.14)")) – number of pixels to pad array on all four

- **mode** ( [_str_](https://docs.python.org/3/library/stdtypes.html#str "(in Python v3.14)") _or_ _function_) – define the method for determining padded values


Returns:

**(array, transform)** – Tuple of new array and affine transform

Return type:

[tuple](https://docs.python.org/3/library/stdtypes.html#tuple "(in Python v3.14)")

Notes

See [`numpy.pad()`](https://numpy.org/doc/stable/reference/generated/numpy.pad.html#numpy.pad "(in NumPy v2.4)") for details on mode and other kwargs.

Versions**[latest](https://rasterio.readthedocs.io/en/latest/api/rasterio.html)**[stable](https://rasterio.readthedocs.io/en/stable/api/rasterio.html)Downloads[PDF](https://rasterio.readthedocs.io/_/downloads/en/latest/pdf/)On Read the Docs[Project Home](https://app.readthedocs.org/projects/rasterio/?utm_source=rasterio&utm_content=flyout)[Builds](https://app.readthedocs.org/projects/rasterio/builds/?utm_source=rasterio&utm_content=flyout)Search

* * *

[Addons documentation](https://docs.readthedocs.io/page/addons.html?utm_source=rasterio&utm_content=flyout) ― Hosted by
[Read the Docs](https://about.readthedocs.com/?utm_source=rasterio&utm_content=flyout)

This is the latest development version

Some features may not yet be available in the published stable
version. Read the
[stable version of this documentation](https://rasterio.readthedocs.io/en/stable/api/rasterio.html).