from OSM_pkg.data_func import get_lat_lon_grids,get_nearest_RoadDensitypixels_distance_for_each_pixel
from OSM_pkg.gpdDate2Raster_func import get_transform, calculate_lengths_in_grid
from OSM_pkg.iostream import *

def derive_log_rd():
    road_density_tags = ['major_roads','minor_roads','primary','secondary','motorway','trunk','unclassified','residential']
    road_distances_tags = ['major_roads','minor_roads','primary_NearestDistances','secondary_NearestDistances','motorway_NearestDistances','trunk_NearestDistances','unclassified_NearestDistances','residential_NearestDistances']
    for ientry in road_density_tags:
        print('Processing the road density map: {}'.format(ientry))
        RoadDensityMap = load_NA_road_map(YEAR='2023',entry=ientry)
        RoadDensityMap = np.log(RoadDensityMap+1)
        save_log_road_density_distances_mapdata(mapdata=RoadDensityMap,tagname=ientry)
    for ientry in road_distances_tags:
        print('Processing the road distances map: {}'.format(ientry))
        RoadDensityMap = load_RoadDensity_nearest_pixels(nametag=ientry,YEAR='2023',Area='NA')
        RoadDensityMap = np.log(RoadDensityMap+1)
        if ientry == 'major_roads':
            ientry = 'major_roads_NearestDistances'
        elif ientry == 'minor_roads':
            ientry = 'minor_roads_NearestDistances'
        else:
            None
        save_log_road_density_distances_mapdata(mapdata=RoadDensityMap,tagname=ientry)
    return
def derive_aggregated_RoadVariablesMap(YEAR_list):
    major_roads = ['motorway', 'trunk', 'primary', 'secondary']
    minor_roads = ['unclassified', 'residential']
    for index, road_type in enumerate(major_roads):
        print('Processing the road type: {}'.format(road_type))
        if index == 0:
            major_roads_density_map = load_NA_road_map(YEAR='2023',entry=road_type)
            major_roads_nearest_distances_map = load_RoadDensity_nearest_pixels(nametag=road_type+'_NearestDistances',YEAR='2023',Area='NA')
        else:
            major_roads_density_map += load_NA_road_map(YEAR='2023',entry=road_type)
            temp_road_nearest_distances_map = load_RoadDensity_nearest_pixels(nametag=road_type+'_NearestDistances',YEAR='2023',Area='NA')
            major_roads_nearest_distances_map = np.minimum(major_roads_nearest_distances_map,temp_road_nearest_distances_map)
    for index, road_type in enumerate(minor_roads):
        if index == 0:
            minor_roads_density_map = load_NA_road_map(YEAR='2023',entry=road_type)
            minor_roads_nearest_distances_map = load_RoadDensity_nearest_pixels(nametag=road_type+'_NearestDistances',YEAR='2023',Area='NA')
        else:
            minor_roads_density_map += load_NA_road_map(YEAR='2023',entry=road_type)
            temp_road_nearest_distances_map = load_RoadDensity_nearest_pixels(nametag=road_type+'_NearestDistances',YEAR='2023',Area='NA')
            minor_roads_nearest_distances_map = np.minimum(minor_roads_nearest_distances_map,temp_road_nearest_distances_map)
            
    for iyear in YEAR_list:
        print('Processing the year: {}'.format(iyear))
        save_NA_road_map(YEAR=iyear,entry='major_roads',RoadDensityMap=major_roads_density_map)
        save_RoadDensity_nearest_pixels(mapdata=major_roads_nearest_distances_map,nametag='major_roads',YEAR=iyear,Area='NA')
        save_NA_road_map(YEAR=iyear,entry='minor_roads',RoadDensityMap=minor_roads_density_map)
        save_RoadDensity_nearest_pixels(mapdata=minor_roads_nearest_distances_map,nametag='minor_roads',YEAR=iyear,Area='NA')
        print('Finish the aggregated road variables map for year {}!'.format(YEAR_list))
    return

def derive_NearestPixels_RoadDensity(YYYY_list,entry_name):
    RoadDensityMap = load_NA_road_map('2020',entry_name)
    SATLAT,SATLON = load_NA_GeoLatLon()
    RoadDensityMap_Pixels_index = np.where(RoadDensityMap>0)
    RoadDensityMap_Pixels_Lat = SATLAT[RoadDensityMap_Pixels_index[0]]
    RoadDensityMap_Pixels_Lon = SATLON[RoadDensityMap_Pixels_index[1]]
    get_nearest_RoadDensitypixels_distance_for_each_pixel(RoadDensity_Pixels_Lat=RoadDensityMap_Pixels_Lat,RoadDensity_Pixels_Lon=RoadDensityMap_Pixels_Lon,
                                                          init_nametag=entry_name,YYYY_lists=YYYY_list,Area='NA')
    return 


def derive_raster_RoadDensityMap_forRegions(Country, Region_List, OSM_YEAR,entries_list,head_index='fclass',resolution=0.01):
    for iregion in Region_List:
        init_shp_data = load_road_shpfile(YEAR=OSM_YEAR,Country=
                                          Country,Region=iregion)
        for ientry in entries_list:
            print('Region: {}, Entry: {}'.format(iregion,ientry))
            road_data = get_certain_entries(init_data=init_shp_data,head_index=head_index,entry=ientry)
            lat_values, lon_values = get_lat_lon_grids(gdf=road_data,resolution=resolution)
            print('lat_values: {}, \n lon_values: {}'.format(len(lat_values),len(lon_values)))
            transform = get_transform(lat_min=np.min(lat_values),lon_min=np.min(lon_values),resolution=resolution)
            RoadDensityMap = calculate_lengths_in_grid(gdf=road_data,resolution=resolution,n_lat=len(lat_values),n_lon=len(lon_values),
                                                     transform=transform)
            save_region_RoadMapDensity(YEAR=OSM_YEAR,entry=ientry,Region=iregion,RoadDensityMap=RoadDensityMap,lat_values=lat_values,lon_values=lon_values)
    return


def derive_raster_RoadDensityMap_forNA(Region_List, entries_list, OSM_YEAR_list, OutputMap_YEAR_list):
    for iOSM_year in range(len(OSM_YEAR_list)):
        for ientry in entries_list:
            NA_lat = np.linspace(10.005,69.995,6000)
            NA_lon = np.linspace(-179.995,-40.005,14000)
            NA_lat = np.round(NA_lat, decimals=5)
            NA_lon = np.round(NA_lon, decimals=5)
            NA_map = np.zeros((len(NA_lat),len(NA_lon)),dtype = np.float64)    
            for iregion in Region_List:
                print('Entry: {}, Region: {},'.format(ientry, iregion))
                RoadDensityMap, lat_values, lon_values = load_region_RoadMapDensity(YEAR=OSM_YEAR_list[iOSM_year],entry=ientry,Region=iregion)
                print(NA_lat)
                temp_NA_lat = NA_lat.copy()
                temp_NA_lon = NA_lon.copy()
                temp_NA_lat = abs(temp_NA_lat-lat_values[0])
                temp_NA_lon = abs(temp_NA_lon-lon_values[0])
                NA_lat_min_index = np.where(temp_NA_lat==np.min(temp_NA_lat))[0][0]
                NA_lon_min_index = np.where(temp_NA_lon==np.min(temp_NA_lon))[0][0]
                print(NA_lat_min_index,NA_lon_min_index)
                NA_map[NA_lat_min_index:NA_lat_min_index+len(lat_values),NA_lon_min_index:NA_lon_min_index+len(lon_values)] += RoadDensityMap
                
            for ioutput_year in OutputMap_YEAR_list[iOSM_year]:
                Output_NA_map = NA_map[:,1000:14000]
                save_NA_road_map(YEAR=ioutput_year,entry=ientry,RoadDensityMap=Output_NA_map)
    return