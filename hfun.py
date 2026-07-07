import numpy as np

hfun_min = 12.0    # Grid distance (km) in refinement region


def get_hfun(longitude, latitude):
    # Refinement center location (degrees)
    center_lat, center_lon = 38.0, -95.0

    # Earth radius in MPAS-A (km)
    r_earth = 6371.229

    # Convert center location to Cartesian coordinates (unit sphere)
    x_c, y_c, z_c = geo_to_cartesian(np.radians(center_lon), np.radians(center_lat))
    p_center = np.array([x_c, y_c, z_c])

    # Convert input longitues and latitudes (radians) to Cartesian coordinates (unit sphere)
    x, y, z = geo_to_cartesian(longitude, latitude)
    p = np.column_stack((x.flatten(), y.flatten(), z.flatten()))

    # Compute distance (km) to refinement center on the unit sphere
    r = r_earth * unit_sphere_distance(p_center, p)

    # Return grid distances
    return h(r)


def h(r):
   t_begin = 2600.0         # Radial distance (km) to begin transition from fine to coarse
   t_end = 2600.0 + 1600.0  # Radial distance (km) to end transition from fine to coarse
   h_min = hfun_min         # Grid distance (km) in refinement region
   h_max = 60.0             # Grid distance (km) outside refinement region and transition

   hires_mask = r < t_begin
   transition_mask = np.logical_and(r >= t_begin, r < t_end)
   lowres_mask = r >= t_end

   ret = np.zeros_like(r)
   ret[hires_mask] = h_min
   ret[transition_mask] = h_min + (r[transition_mask] - t_begin) * (h_max - h_min) / (t_end - t_begin)
   ret[lowres_mask] = h_max

   return ret


def geo_to_cartesian(lam, phi):
    x = np.cos(lam) * np.cos(phi)
    y = np.sin(lam) * np.cos(phi)
    z = np.sin(phi)

    return (x, y, z)


def unit_sphere_distance(p, q_arr):
    return np.arccos(q_arr @ p)

if __name__ == "__main__":
    from shapely.geometry import Polygon
    import cartopy
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mticker
    import matplotlib

    res = 0.5   # Resolution (degrees) of the plotting grid

    proj = cartopy.crs.PlateCarree(0.0)
    ax = plt.axes(projection=proj)
    ax.set_global()

    cmap = matplotlib.colormaps.get_cmap('Blues_r')

    cells = []
    for lat in np.arange(-90.0, 90.0, res):
        for lon in np.arange(-180.0, 180.0, res):
            lon_corners = [lon, lon + res, lon + res, lon]
            lat_corners = [lat, lat, lat + res, lat + res]
            cells.append(Polygon(np.array(list(zip(lon_corners,lat_corners)))))

    latc = np.arange(-90.0 + 0.5*res, 90.0, res)
    lonc = np.arange(-180.0 + 0.5*res, 180.0, res)
    lons, lats = np.meshgrid(lonc, latc)
    h = get_hfun(np.deg2rad(lons), np.deg2rad(lats)).flatten()

    norm = plt.Normalize(vmin=np.min(h), vmax=np.max(h))

    ax.add_geometries(cells, cartopy.crs.PlateCarree(), facecolors=cmap(norm(h)), edgecolors=cmap(norm(h)), linewidth=0.03)

    gl = ax.gridlines(crs=cartopy.crs.PlateCarree(), draw_labels=True,
        linewidth=0.3, color='black', alpha=1.0, linestyle='--')

    gl.top_labels = False
    gl.left_labels = False

    xticks = np.arange(-180, 180, 15)
    yticks = np.arange(-90, 90, 15)

    gl.ylocator = mticker.FixedLocator(yticks)
    gl.xlocator = mticker.FixedLocator(xticks)

    ax.add_feature(cartopy.feature.COASTLINE, linewidth=0.5, edgecolor='black')

    print('Saving HFUN plot to hfun.pdf')
    plt.savefig('hfun.pdf', bbox_inches='tight', transparent=True)
