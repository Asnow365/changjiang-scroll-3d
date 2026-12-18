"""Render the handscroll in perspective or orthographic projection. Run from the project root."""
from pathlib import Path
import ctypes as ct
import os
import sys
import time
import subprocess
from PIL import Image
import numpy as np


def open_city(w,h):
    dll=ct.CDLL(os.environ.get("CITY_LIB","./paint.so"))
    dll.startCity.argtypes=[ct.c_int]*2
    dll.startCity.restype=None
    dll.cityFrame.argtypes=[ct.c_void_p]*3
    dll.cityFrame.restype=None
    dll.exposeCity.argtypes=[ct.c_void_p]*2
    dll.exposeCity.restype=None
    dll.startCity(w,h)
    img=np.empty((h,w,3),np.uint8)
    dep=np.empty((h,w),np.float32)
    def draw(cam,nextcam=None):
        p=params(cam)
        dll.cityFrame(p.ctypes.data,img.ctypes.data,dep.ctypes.data)
        if nextcam is not None:
            other=params(nextcam)
            dll.exposeCity(other.ctypes.data,img.ctypes.data)
        return img
    return draw

def params(cam):
    x,y,z,d,a,b,t,n,s,e,f,*projection=cam
    return np.array([x,y,z,d,a,b,t,d,0.,0.,n,s,e,f,-1. if projection else 0.],np.float32)
