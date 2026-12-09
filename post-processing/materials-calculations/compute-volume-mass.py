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
# Mass and volume calculations by extracting the data from .h5
#
########################################################################
#
# imports
#
import openmc
import csv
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
# CONFIGURATION
#
volumeh5='volume_1.h5'
summaryh5='summary.h5'
outputfile='volume_mass.out'
#
########################################################################
#
# LOAD
#
### files
#
summary = openmc.Summary(summaryh5)
geometry = summary.geometry
#
### volume
#
volume=openmc.VolumeCalculation.from_hdf5(volumeh5)
cells=geometry.get_all_cells()
#
########################################################################
#
# EXTRACT DATA
#
for cell_id,vol_ufloat in volume.volumes.items():
    cell=cells.get(cell_id)
    if cell is None:
        continue
#
volume_calculation=vol_ufloat.nominal_value
volume_uncertainty=vol_ufloat.std_dev
#
surfaces=summary.geometry.get_all_surfaces()
for surface_id,surface in surfaces.items():
    if hasattr(surface,'r'):
        radius=surface.r
#
########################################################################
#
# CALCULATIONS
#
if isinstance(cell.fill, openmc.Material):
    material=cell.fill.name or f"Material_{cell.fill.id}"
    density=cell.fill.get_mass_density()
    mass=volume_calculation*density
    mass_uncertainty=volume_uncertainty*density
else:
    material="Void"
    density=0.0
    mass=0.0
    mass_uncertinaty=0.0
#
########################################################################
#
# WRITE
#
with open(outputfile, "w") as writefile:
    writefile.write(
        "%-15s %-15s %-15s %-15s %-15s %-15s %-15s %-15s %-15s\n"
        % (
            "ID",
            "Name",
            "Material",
            "Volume (cc)",
            "Uncertainty",
            "Density (g/cc)",
            "Mass (g)",
            "Uncertainty",
            "Radius (cm)"
        )
        + "%-15i %-15s %-15s %-15.2f %-15.3f %-15.2f %-15.2f %-15.3f %-15.3f\n"
        % (
            cell.id,
            cell.name or "unnamed",
            material,
            volume_calculation,
            volume_uncertainty,
            density,
            mass,
            mass_uncertainty,
            radius,
        )
    )
#with open(outputfile,"w") as writefile:
#writefile.write(
#        "%-10s %-25s %-25s %-18s %-18s %-15s %-18s %-18s\n"
#        %(
#         "ID",
#         "Name",
#         "Material",
#         "Volume",
#         "Uncertainty",
#         "Density",
#         "Mass",
#         "Uncertainty",
#       )
#    "%-10i %-25s %-25s %-18.6e %-18.6e %-15.6f %-18.6e %-18.6e\n"
#    % (
#        cell.id,
#        cell.name or "unnamed",
#        material,
#        volume_calculation,
#        volume_uncertainty,
#        density,
#        mass,
#        mass_uncertainty,
#    )
#)
#    filewriter=csv.writer(writefile,delimiter="\t")
#    filewriter.writerow(
#    filewriter.writerow(
#        [
#        cell.id,
#        cell.name or "unnamed",
#        material,
#        f"{volume_calculation:.2f}",
#        f"{volume_uncertainty:.2f}",
#        f"{density:.2f}",
#        f"{mass:.2f}",
#        f"{mass_uncertainty:.2f}",
#        ]
#    )
#
########################################################################
