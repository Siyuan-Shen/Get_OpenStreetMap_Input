import numpy as np
from OSM_pkg.Assemble_Func import derive_NearestPixels_RoadDensity
import argparse

parser=argparse.ArgumentParser()
parser.add_argument('-R','--RoadEntry',type=str)
roadentry = parser.parse_args().RoadEntry
if __name__ == '__main__':
    YEAR_List = ['1998','1999','2000','2001','2002','2003','2004','2005','2006','2007','2008','2009',
                                          '2010','2011','2012','2013','2014','2015','2016','2017','2018','2019','2020','2021','2022','2023']
    derive_NearestPixels_RoadDensity(YYYY_list=YEAR_List,entry_name=roadentry)
    
