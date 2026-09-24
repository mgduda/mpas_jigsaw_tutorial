import numpy as np

hfun_min = 3.0 

def get_hfun(longitude, latitude):
    hfun_conus = get_hfun_conus(longitude, latitude)
    hfun_taiwan = get_hfun_taiwan(longitude, latitude)
    hfun_brazil = get_hfun_brazil(longitude, latitude)

    return np.minimum(np.minimum(hfun_conus, hfun_taiwan), hfun_brazil)

def get_hfun_conus(longitude, latitude):
    center_lat, center_lon = 38.0, -88.0
    r = distance_to_center(longitude, latitude, center_lon, center_lat,
                           aspect_ew=1.4, aspect_ns=0.8, rotation=15.0)
    return h(r, t_begin=1000.0, t_end=1000.0 + 1500.0)

def get_hfun_taiwan(longitude, latitude):
    center_lat, center_lon = 23.7, 121.0
    r = distance_to_center(longitude, latitude, center_lon, center_lat)
    return h(r, t_begin=300.0, t_end=300.0 + 1500.0)

def get_hfun_brazil(longitude, latitude):
    center_lat, center_lon = 2.0, -60.0
    r = distance_to_center(longitude, latitude, center_lon, center_lat,
                           aspect_ew=1.90, aspect_ns=0.8, rotation=-10.0)
    return h(r, t_begin=1000.0, t_end=1000.0 + 1500.0)

def distance_to_center(longitude, latitude, center_lon, center_lat,
                       aspect_ew=1.0, aspect_ns=1.0, rotation=0.0):
    r_earth = 6371.229

    if aspect_ew == 1.0 and aspect_ns == 1.0:
        x_c, y_c, z_c = geo_to_cartesian(np.radians(center_lon), np.radians(center_lat))
        p_center = np.array([x_c, y_c, z_c])
        x, y, z = geo_to_cartesian(longitude, latitude)
        p = np.column_stack((x.flatten(), y.flatten(), z.flatten()))
        return r_earth * unit_sphere_distance(p_center, p)

    dlon = longitude.flatten() - np.radians(center_lon)
    dlon = (dlon + np.pi) % (2.0 * np.pi) - np.pi 
    dlat = latitude.flatten() - np.radians(center_lat)

    d_ew = r_earth * dlon * np.cos(np.radians(center_lat)) 
    d_ns = r_earth * dlat 

    theta = np.radians(rotation)
    d_major =  d_ew * np.cos(theta) + d_ns * np.sin(theta) 
    d_minor = -d_ew * np.sin(theta) + d_ns * np.cos(theta)

    return np.sqrt((d_major / aspect_ew) ** 2 + (d_minor / aspect_ns) ** 2)

def tau(x):
   return (95160.0 * x
         + 23760.0 * np.sin(2 * x)
         - 7425.0 * np.sin(4 * x)
         + 2200.0 * np.sin(6 * x)
         - 495.0 * np.sin(8 * x)
         + 72.0 * np.sin(10 * x)
         - 5.0 * np.sin(12 * x)) / 122880.0

def tau_norm(x):
   return (tau(np.pi * x - 0.5 * np.pi) - tau(-0.5 * np.pi)) / (tau(0.5 * np.pi) - tau(-0.5 * np.pi))

def h(r, t_begin, t_end):
   h_min = hfun_min   
   h_max = 15.0  

   hires_mask = r < t_begin
   transition_mask = np.logical_and(r >= t_begin, r < t_end)
   lowres_mask = r >= t_end

   ret = np.zeros_like(r)
   ret[hires_mask] = h_min
   ret[transition_mask] = h_min + (h_max - h_min) * tau_norm((r[transition_mask] - t_begin) / (t_end - t_begin))
   ret[lowres_mask] = h_max

   return ret

def geo_to_cartesian(lam, phi):
    x = np.cos(lam) * np.cos(phi)
    y = np.sin(lam) * np.cos(phi)
    z = np.sin(phi)

    return (x, y, z)

def unit_sphere_distance(p, q_arr):
    return np.arccos(np.clip(q_arr @ p, -1.0, 1.0))

