import netCDF4 as nc
import geopandas as gpd
import os
import numpy as np
from OSM_pkg.utils import *

def save_log_road_density_distances_mapdata(mapdata,tagname:str):
    outdir =  '/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/OpenStreetMap_log_road_map_data/'
    if not os.path.isdir(outdir):
        os.makedirs(outdir)
    outfile = outdir + 'OpenStreetMap-{}-LogRoadMap_001x001.npy'.format(tagname)
    print(outfile)
    np.save(outfile,mapdata)
    return
def save_RoadDensity_nearest_pixels(mapdata,nametag,YEAR,Area):
    outdir = RoadDensity_nearest_distance_outdir + '{}/'.format(nametag)
    if not os.path.isdir(outdir):
        os.makedirs(outdir)
    outfile = outdir + 'OpenStreetMap-{}-NearestDistanceforEachPixel_001x001_{}_{}.npy'.format(nametag,Area,YEAR)
    print(outfile)
    np.save(outfile,mapdata)
    return

def load_RoadDensity_nearest_pixels(nametag,YEAR,Area):
    indir = RoadDensity_nearest_distance_outdir + '{}/'.format(nametag)
    infile = indir + 'OpenStreetMap-{}-NearestDistanceforEachPixel_001x001_{}_{}.npy'.format(nametag,Area,YEAR)
    if not os.path.isfile(infile):
        print('The file {} does not exist!'.format(infile))
        return None
    
    RoadDensity_nearest_distance_map = np.load(infile)
    return RoadDensity_nearest_distance_map

def load_NA_GeoLatLon():
    indir = '/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/'
    lat_infile = indir + 'tSATLAT_NA.npy'
    lon_infile = indir + 'tSATLON_NA.npy'
    NA_GeoLAT = np.load(lat_infile)
    NA_GeoLON = np.load(lon_infile)
    return NA_GeoLAT, NA_GeoLON

def load_NA_GeoLatLon_Map():
    indir = '/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/'
    lat_infile = indir + 'tSATLAT_NA_MAP.npy'
    lon_infile = indir + 'tSATLON_NA_MAP.npy'
    NA_GeoLAT_MAP = np.load(lat_infile)
    NA_GeoLON_MAP = np.load(lon_infile)
    return NA_GeoLAT_MAP, NA_GeoLON_MAP

def load_road_shpfile(YEAR,Country,Region):
    indir = '/my-projects/OpenStreetMap/shapefiles/{}/{}/{}-latest-free/'.format(YEAR,Country,Region)
    infile = indir + 'gis_osm_roads_free_1.shp'
    init_data = gpd.read_file(infile)
    return init_data

def get_certain_entries(init_data,head_index,entry):
    road_data    = init_data[init_data[head_index]==entry]
    return road_data

def load_region_RoadMapDensity(YEAR,entry,Region):
    indir = '/my-projects/OpenStreetMap/raster_ncfiles/{}/{}/'.format(YEAR,entry)
    infile = indir + 'OpenStreetMap-{}-RoadDensityMap_{}_{}.nc'.format(entry,Region,YEAR)
    MapData = nc.Dataset(infile)
    lat = MapData.variables['lat'][:]
    lon = MapData.variables['lon'][:]
    RoadDensityMap = MapData.variables[entry][:]
    RoadDensityMap = np.array(RoadDensityMap)
    return RoadDensityMap, lat, lon

def save_region_RoadMapDensity(YEAR,entry,Region,RoadDensityMap,lat_values,lon_values):
    outdir = '/my-projects/OpenStreetMap/raster_ncfiles/{}/{}/'.format(YEAR,entry)
    if not os.path.isdir(outdir):
        os.makedirs(outdir)
    outfile = outdir + 'OpenStreetMap-{}-RoadDensityMap_{}_{}.nc'.format(entry,Region,YEAR)
    lat_size = len(lat_values)
    lon_size = len(lon_values)
    lat_delta = 0.01
    lon_delta = 0.01

    MapData = nc.Dataset(outfile,'w',format='NETCDF4')
    MapData.TITLE = 'Open Street Map - {} Road Denstity (km/grid) over {} Area.'.format(entry, Region)
    MapData.LAT_DELTA = lat_delta
    MapData.LON_DELTA = lon_delta

    lat = MapData.createDimension("lat",lat_size)
    lon = MapData.createDimension("lon",lon_size)
    RoadDensity = MapData.createVariable(entry,'f4',('lat','lon',))
    latitudes = MapData.createVariable("lat","f4",("lat",))
    longitudes = MapData.createVariable("lon","f4",("lon",))
    latitudes[:] = lat_values
    longitudes[:] = lon_values
    latitudes.units = 'degrees north'
    longitudes.units = 'degrees east'
    latitudes.standard_name = 'latitude'
    latitudes.long_name = 'latitude'
    longitudes.standard_name = 'longitude'
    longitudes.long_name = 'longitude'
    RoadDensity.units = 'km/grid'
    RoadDensity.long_name = 'Open Street Map {} Road Density[km/grid]'.format(entry)
    RoadDensity[:] = RoadDensityMap
    return

def save_NA_road_map(YEAR,entry,RoadDensityMap):
    outdir = '/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/OpenStreetMap_RoadDensity_input/' + '{}/'.format(YEAR)
    if not os.path.isdir(outdir):
        os.makedirs(outdir)
    outfile = outdir + 'OpenStreetMap-NorthAmerica-{}-RoadDensityMap_{}.npy'.format(entry,YEAR)
    print(outfile)
    np.save(outfile, RoadDensityMap)
    return

def load_NA_road_map(YEAR,entry):
    indir = '/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/OpenStreetMap_RoadDensity_input/' + '{}/'.format(YEAR)
    infile = indir + 'OpenStreetMap-NorthAmerica-{}-RoadDensityMap_{}.npy'.format(entry,YEAR)
    RoadDensityMap = np.load(infile)
    return RoadDensityMap
