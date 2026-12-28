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
import numpy
#
# command line
#
from sys import argv
script=argv
#
########################################################################
#
# CONFIGURATION
#
volumeh5='volume_1.h5'
summaryh5='summary.h5'
outputfile='volume_mass.out'
statepoint='statepoint.150.h5' #filename will change
#
########################################################################
#
# LOAD
#
### files
#
summary=openmc.Summary(summaryh5)
geometry=summary.geometry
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
    title=cell.fill.name or f"Material_{cell.fill.id}"
    nuclide=",".join(cell.get_nuclides()) or "None"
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
# KEFF
#
with openmc.StatePoint(statepoint) as statepoint:
    keff_mean=statepoint.keff.nominal_value
    keff_std=statepoint.keff.std_dev
#
confidence_95=1.96*keff_std
lower95=keff_mean-confidence_95
upper95=keff_mean+confidence_95
#
########################################################################
# WRITE
#
with open(outputfile, "w") as writefile:
    writefile.write(
        "%-15s %-15s %-15s %-15s %-15s %-15s %-15s %-15s %-15s %-15s %-15s %-15s\n"
        % (
            "ID",
            "Name",
            "Material",
            "Volume (cc)",
            "Uncertainty",
            "Density (g/cc)",
            "Mass (g)",
            "Uncertainty",
            "Radius (cm)",
            "mean keff",
            "lower 95%",
            "upper 95%",
        )
        + "%-15i %-15s %-15s %-15.2f %-15.3f %-15.2f %-15.2f %-15.3f %-15.3f %-15.5f %-15.5f %-15.5f\n"
        % (
            cell.id,
            cell.name or "unnamed",
            nuclide,
            volume_calculation,
            volume_uncertainty,
            density,
            mass,
            mass_uncertainty,
            radius,
            keff_mean,
            lower95,
            upper95,
        )
    )
#
########################################################################
