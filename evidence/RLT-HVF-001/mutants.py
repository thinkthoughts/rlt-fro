"""Apply named mutants to candidate roms_regrid.py; print the source for one mutant. Usage: python -I mutants.py SRC NAME"""
import sys, re
src = open(sys.argv[1]).read(); name = sys.argv[2]
def nth(s, old, new, n):  # replace n-th (0-based) occurrence
    parts = s.split(old); return old.join(parts[:n+1]) + new + old.join(parts[n+1:])
M = {
 "only_rho_fixed": lambda s: s[:s.index("def roms_regrid_u")] + s[s.index("def roms_regrid_u"):].replace('"degrees_east"', '"TMP"').replace('"degrees_north"', '"degrees_east"').replace('"TMP"', '"degrees_north"'),
 "units_removed": lambda s: re.sub(r', \{"units": "degrees_(east|north)"\}', '', s),
 "cf_alt_degree_east": lambda s: s.replace('"degrees_east"', '"degree_east"').replace('"degrees_north"', '"degree_north"'),
 "u_stagger_removed": lambda s: s.replace('    romsfile=romsfile.interp(xi_u=romsfile.xi_u+0.5)\n', ''),
 "u_stagger_sign_flipped": lambda s: s.replace('xi_u+0.5', 'xi_u-0.5'),
 "v_slice_removed": lambda s: s.replace('    grid=grid.isel(eta_rho=slice(0,len(grid.eta_rho)-1))\n', ''),
 "method_conservative": lambda s: s.replace('"bilinear"', '"conservative"'),
 "lon_step_from_xi": lambda s: s.replace('lon_step=((lon_max-lon_min)/len(grid.eta_rho))', 'lon_step=((lon_max-lon_min)/len(grid.xi_rho))'),
 "lon_values_shifted": lambda s: s.replace('np.arange(lon_min, lon_max, lon_step)', 'np.arange(lon_min, lon_max, lon_step)+1'),
}
out = M[name](src); assert out != src, name; sys.stdout.write(out)