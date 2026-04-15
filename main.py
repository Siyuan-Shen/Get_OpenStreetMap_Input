from OSM_pkg.Assemble_Func import derive_raster_RoadDensityMap_forRegions, derive_raster_RoadDensityMap_forNA
import argparse


parser=argparse.ArgumentParser()
parser.add_argument('--Country',type=str)
parser.add_argument('--regions_list',nargs='+',type=str)
parser.add_argument('--Entry_List_forRegional_RoadDensityMap',nargs='+',type=str)

USA_states = ['alabama','alaska','arizona','arkansas','colorado','connecticut','delaware','district-of-columbia','florida','georgia','hawaii',
'idaho','illinois','indiana','iowa','kansas','kentucky','louisiana','maine','maryland','massachusetts','michigan',
'minnesota','mississippi','missouri','montana','nebraska','nevada','new-hampshire','new-jersey','new-mexico','new-york','norcal',
'north-carolina','north-dakota','ohio','oklahoma','oregon','pennsylvania','puerto-rico','rhode-island','socal','south-carolina','south-dakota',
'tennessee','texas','utah','vermont','virginia','washington','west-virginia','wisconsin','wyoming',]

Canada_Provinces = ['alberta','british-columbia','manitoba','new-brunswick','newfoundland-and-labrador','northwest-territories',
'nova-scotia','nunavut','ontario','prince-edward-island','quebec','saskatchewan','yukon']


derive_regional_RoadDensityMap_switch  = False
Country_froRegional_RoadDensityMap     = parser.parse_args().Country
OSM_YEAR_froRegional_RoadDensityMap    = 2024
Region_List_forRegional_RoadDensityMap = parser.parse_args().regions_list
Entry_List_forRegional_RoadDensityMap  = parser.parse_args().Entry_List_forRegional_RoadDensityMap

derive_NA_RoadDensityMap_switch        = True
Region_List_forNA_RoadDensityMap       = ['alabama','alaska','arizona','arkansas','colorado','connecticut','delaware','district-of-columbia','florida','georgia','hawaii',
'idaho','illinois','indiana','iowa','kansas','kentucky','louisiana','maine','maryland','massachusetts','michigan',
'minnesota','mississippi','missouri','montana','nebraska','nevada','new-hampshire','new-jersey','new-mexico','new-york','norcal',
'north-carolina','north-dakota','ohio','oklahoma','oregon','pennsylvania','puerto-rico','rhode-island','socal','south-carolina','south-dakota',
'tennessee','texas','utah','vermont','virginia','washington','west-virginia','wisconsin','wyoming','alberta','british-columbia','manitoba','new-brunswick','newfoundland-and-labrador','northwest-territories',
'nova-scotia','nunavut','ontario','prince-edward-island','quebec','saskatchewan','yukon']
Entry_List_forNA_RoadDensityMap = ['residential']#['motorway','primary','secondary','trunk','unclassified']#,'trunk','unclassified',]#['motorway','primary','secondary','trunk','unclassified','residential']
OSM_YEAR_List                          = ['2024']
OutputMap_YEAR_List                    = [['1998','1999','2000','2001','2002','2003','2004','2005','2006','2007','2008','2009',
                                          '2010','2011','2012','2013','2014','2015','2016','2017','2018','2019','2020','2021','2022','2023']]     
if __name__ == '__main__':
    if derive_regional_RoadDensityMap_switch:
        derive_raster_RoadDensityMap_forRegions(Country=Country_froRegional_RoadDensityMap,Region_List=Region_List_forRegional_RoadDensityMap,OSM_YEAR=OSM_YEAR_froRegional_RoadDensityMap,
                                                entries_list=Entry_List_forRegional_RoadDensityMap,head_index='fclass',resolution=0.01)
    
    if derive_NA_RoadDensityMap_switch:
        derive_raster_RoadDensityMap_forNA(Region_List=Region_List_forNA_RoadDensityMap,entries_list=Entry_List_forNA_RoadDensityMap,OSM_YEAR_list=OSM_YEAR_List,OutputMap_YEAR_list=OutputMap_YEAR_List)
