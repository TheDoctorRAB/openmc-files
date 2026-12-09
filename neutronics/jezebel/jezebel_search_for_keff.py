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
from sys import argv
script=argv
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
# GLOBAL
#
material_name1='Pu239'
cell_name1='Sphere'
#
### geometry
#
sphere_radius=5.0 #cm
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
pu239='Pu239'
pu239_density=19.84 #g/cc
pu239_wfraction=1.0
#
### settings
#
krun='eigenvalue'
particles=10000
inactive=50
batches=150
#
### calculations
#
volume_samples=100_000
xmin=-10.0
ymin=-10.0
zmin=-10.0
xmax=10.0
ymax=10.0
zmax=10.0
#
########################################################################
#
# MATERIALS
#
plutonium=openmc.Material(name=material_name1)
plutonium.add_nuclide(pu239,pu239_wfraction,percent_type=weight)
plutonium.set_density(g_cc,pu239_density)
#
materials=openmc.Materials([plutonium])
materials.export_to_xml()
#
########################################################################
#
# GEOMETRY
#
sphere_surface=openmc.Sphere(x0=x,y0=y,z0=z,r=sphere_radius,boundary_type='vacuum')
sphere_cell=openmc.Cell(name=cell_name1,fill=plutonium,region=-sphere_surface)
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
spatial_distribution=openmc.stats.spherical_uniform(r_outer=sphere_radius,origin=(x,y,z))
settings.source=openmc.IndependentSource(space=spatial_distribution,constraints={'fissionable':True})
#
########################################################################
#
# TALLIES
#
### F2
#
#surface_filter=openmc.SurfaceFilter(sphere_surface)
#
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
