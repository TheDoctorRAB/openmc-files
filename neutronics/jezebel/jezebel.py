########################################################################
#
# @TheDoctorRAB
#
########################################################################
#
# OpenMC
#
########################################################################
#
# Jezebel
#
########################################################################
#
# Model notes
#
# Bare Pu Sphere
# Origin - 000 sphere center
#
########################################################################
#
# imports
#
import openmc
import numpy
import matplotlib
import matplotlib.pyplot as plot
from matplotlib.ticker import MultipleLocator
#
# command line
#
import sys
from sys import argv
from pathlib import Path
script=argv
#
### function directory
#
function_dir=Path(__file__).resolve().parents[2] / "post-processing/surface-area"
sys.path.insert(0, str(function_dir))
#
from sphere_surface_area import sphere_surface_area
#
###
#
# screen resolution
#
import tkinter
root=tkinter.Tk()
#
########################################################################
#
# SCREEN RESOLUTION
#
###
#
# pixels
#
width=root.winfo_screenwidth()
height=root.winfo_screenheight()
#
###
#
# mm
#
width_mm=root.winfo_screenmmwidth()
height_mm=root.winfo_screenmmheight()
#
###
#
# in
#
width_in=width_mm/25.4
height_in=height_mm/25.4
#
###
#
# dpi
#
width_dpi=width/width_in
height_dpi=height/height_in
#
dpi_values=(96,120,144,168,192)
current_dpi=width_dpi
minimum=1000
#
for dval in dpi_values:
  difference=abs(dval-width_dpi)
  if difference<minimum:
    minimum=difference
    current_dpi=dval
#
###
#
# output to screen
#
print('width: %i px, height: %i px'%(width,height))
print('width: %i mm, height: %i mm'%(width_mm,height_mm))
print('width: %0.f in, height: %0.f in'%(width_in,height_in))
print('width: %0.f dpi, height: %0.f dpi'%(width_dpi,height_dpi))
print('size is %0.f %0.f'%(width,height))
print('current DPI is %0.f' % (current_dpi))
#
########################################################################
#
# FUNCTION DDIRECTORY
#

# GLOBAL
#
title='Jezebel'
#
### geometry
#
cell1='Core'
core_radius=9.3 #cm
vacuum='vacuum'
#
### coordinates
#
x=0.0
y=0.0
z=0.0
#
### materials
#
weight='wo'
atom_barn='ao'
g_cc='g/cm3'
#
nuclide1='Pu239'
nuclide1_density=19.84 #g/cc
nuclide1_wfraction=1.0
#
### settings
#
krun='eigenvalue'
particles=100000
inactive=5
batches=25
fission='fissionable'
#
### tallies
f2title='Surface flux outward normal'
#
### other calculations
#
volume_samples=10_000_000
xmin=-100.0
ymin=-100.0
zmin=-100.0
xmax=100.0
ymax=100.0
zmax=100.0
#
########################################################################
#
# MATERIALS
#
material_composition=openmc.Material(name=title)
material_composition.add_nuclide(nuclide1,nuclide1_wfraction,percent_type=weight)
material_composition.set_density(g_cc,nuclide1_density)
#
materials=openmc.Materials([material_composition])
materials.export_to_xml()
#
########################################################################
#
# GEOMETRY
#
sphere_surface=openmc.Sphere(x0=x,y0=y,z0=z,r=core_radius,boundary_type=vacuum)
sphere_cell=openmc.Cell(name=cell1,fill=material_composition,region=-sphere_surface)
#
geometry=openmc.Geometry([sphere_cell])
geometry.export_to_xml()
#
########################################################################
#
# SETTINGS
#
### kcode
#
settings=openmc.Settings()
settings.run_mode=krun
settings.particles=particles
settings.inactive=inactive
settings.batches=batches
#
### ksrc
#
spatial_distribution=openmc.stats.spherical_uniform(r_outer=core_radius,origin=(x,y,z))
settings.source=openmc.IndependentSource(space=spatial_distribution,constraints={fission:True})
#
settings.confidence_intervals=True
#
########################################################################
#
# TALLIES
#
### F2
#
core_surface_area=sphere_surface_area(core_radius)
#
########################################################################
#
# CALCULATIONS
#
### volume
#
volume_calculation=openmc.VolumeCalculation(
    domains=[sphere_cell],
    samples=volume_samples,
    lower_left=(xmin,ymin,zmin),
    upper_right=(xmax,ymax,zmax),
)
#
settings.volume_calculations=[volume_calculation]
settings.export_to_xml()
#
openmc.calculate_volumes()
#
########################################################################
#
# RUN
#
openmc.run(output=True)
#
########################################################################
#
# 95 confidence
#
with openmc.StatePoint(f'statepoint.{settings.batches}.h5') as statepoint:
    print("keff (95%% confidence) = %.5f +/- %.5f" % (statepoint.keff.nominal_value,1.96*statepoint.keff.std_dev))
#
########################################################################
