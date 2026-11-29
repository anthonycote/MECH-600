# Inlet profiles

`Generate_inlet_profiles.py` generates OpenFOAM inlet profiles for velocity
`U`, turbulent kinetic energy `k`, dissipation `epsilon`, specific dissipation
`omega`, and Reynolds stresses `R`. It mirrors channel DNS profiles across
the inlet slit instead of prescribing uniform inlet values.

## Data used

Keep these two files beside the script:

- `Channel_profiles.txt`: Duponcheel–Bartosiewicz / channel DNS,
  providing velocity, kinetic energy, and Reynolds stresses.
- `LM_Channel_0180_RSTE_k_prof.dat`: Lee & Moser (2015) channel DNS,
  providing dissipation. This is interpolated onto the first dataset's
  wall-coordinate locations to obtain `epsilon`.

The script then calculates `omega = epsilon / (0.09 * k)`.
The two datasets have similar friction Reynolds numbers (about 182).

## Generate and use the files

Requires Python 3 and NumPy 2.0 or newer.

1. Open a terminal in this `Inlet_Profiles` folder and run:

   ```bash
   python3 Generate_inlet_profiles.py
   ```

2. The script creates a `boundaryData` folder containing:

   ```text
   boundaryData/inlet/
   ├── points
   └── 0/
       ├── U
       ├── k
       ├── epsilon
       ├── omega
       └── R
   ```

3. Copy the generated `boundaryData` folder into your OpenFOAM case's
   `constant` folder, so the files sit at `constant/boundaryData/inlet/`.
   If the case already has boundary data, replace only the intended inlet files.

4. The case's inlet boundary conditions must be configured to read these
   mapped profiles, for example using `timeVaryingMappedFixedValue`.
   The generator does not change the case boundary-condition files.

 
