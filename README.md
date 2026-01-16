# AI Scientist Transfer Array Generator

A simple Python script to generate transfer arrays from CSV sample compositions for use with the `ai_scientist_compound_plate_generation` routine.

## Quick Start

1. **Install Python 3.7+** (if not already installed)
2. **Run the script:**
   ```bash
   python generate_transfer_array.py your_samples.csv
   ```
3. **Copy the transfer array** from the generated JSON file into your routine input
4. **Prepare your reagent plate** using the well map provided

## Installation

No special installation required! Just ensure you have Python 3.7 or later:

```bash
# Check Python version
python --version

# Should show Python 3.7.x or higher
```

The script uses only Python standard library modules (`csv`, `json`, `random`, `argparse`), so no additional packages need to be installed.

## Usage

### Basic Usage

```bash
python generate_transfer_array.py input.csv
```

This will:
- Process the CSV file
- Generate a randomized triplicate plate layout (seed: 42)
- Create a transfer array JSON file: `transfer_array_seed42.json`

### Advanced Options

```bash
# Specify a custom random seed
python generate_transfer_array.py input.csv --seed 123

# Specify custom output file
python generate_transfer_array.py input.csv --output my_transfer_array.json

# Combine options
python generate_transfer_array.py input.csv --seed 123 --output output.json
```

### Command-Line Arguments

- `input_csv` (required): Path to your CSV file with sample compositions
- `--seed` (optional): Random seed for plate layout randomization (default: 42)
- `--output` (optional): Output JSON file path (default: `transfer_array_seed{SEED}.json`)

## Input CSV Format

Your CSV file should have the following format:

```csv
Sample_ID,Novel_Bio_uL,Yeast_Extract_uL,Glycerol_uL,Glucose_uL,NaCl_uL,MgSO4_uL,KCl_uL,NH4SO4_uL,K2HPO4_uL,KH2PO4_uL,MOPS_uL,CaCl2_uL,Trace_Metals_uL,Total_uL
S001,180,0,0,0,0,0,0,0,0,0,0,0,0,180
S002,0,26,0,0,21,15,0,15,26,15,26,15,21,180
...
```

### Required Columns

- **Sample_ID**: Unique identifier for each sample (e.g., S001, S002, ...)
- **Component columns**: Each component must have a column named `{ComponentName}_uL`
  - `Novel_Bio_uL`
  - `Yeast_Extract_uL`
  - `Glycerol_uL`
  - `Glucose_uL`
  - `NaCl_uL`
  - `MgSO4_uL`
  - `KCl_uL`
  - `NH4SO4_uL`
  - `K2HPO4_uL`
  - `KH2PO4_uL`
  - `MOPS_uL`
  - `CaCl2_uL`
  - `Trace_Metals_uL`
- **Total_uL**: Total volume per sample (for verification)

### Notes

- Volumes should be in microliters (µL)
- Use `0` for components not included in a sample
- The script will automatically skip zero-volume transfers
- Maximum 32 samples (96 wells total with 3 replicates each)

## Output Format

The script generates a JSON file with the following structure:

```json
{
  "transfer_array": [
    ["A1", "A1", 180],
    ["B1", "A2", 26],
    ["C1", "A3", 15],
    ...
  ],
  "reagent_plate_map": {
    "Novel_Bio": "A1",
    "Yeast_Extract": "B1",
    "Glycerol": "C1",
    ...
  },
  "destination_plate_layout": {
    "S001": ["A1", "B2", "C3"],
    "S002": ["A2", "B3", "C4"],
    ...
  },
  "metadata": {
    "num_samples": 32,
    "num_replicates": 3,
    "random_seed": 42,
    "total_transfers": 1234
  }
}
```

### Transfer Array Format

The `transfer_array` is a list of transfers in the format:
```json
[source_well, destination_well, volume_uL]
```

Where:
- `source_well`: Well location on the reagent plate (e.g., "A1", "B2")
- `destination_well`: Well location on the destination plate (e.g., "A1", "B2")
- `volume_uL`: Volume to transfer in microliters (e.g., 180, 26, 15)

## Using the Transfer Array in the Routine

1. **Open the generated JSON file** (e.g., `transfer_array_seed42.json`)

2. **Copy the `transfer_array`** value (the entire array)

3. **Paste it into the routine input** when running `ai_scientist_compound_plate_generation`:
   - In the workcell interface, find the `transfer_array` input field
   - Paste the array directly (it should be a valid JSON array)

4. **Example:**
   ```json
   [
     ["A1", "A1", 180],
     ["B1", "A2", 26],
     ["C1", "A3", 15]
   ]
   ```

## Reagent Plate Preparation

Before running the routine, you must prepare a reagent plate with all components in the specified wells.

### Reagent Plate Well Map

Use a **96-well deep well plate** (e.g., `nest_96_wellplate_2ml_deep`) and place components as follows:

| Well | Component |
|------|-----------|
| A1 | Novel_Bio |
| B1 | Yeast_Extract |
| C1 | Glycerol |
| D1 | Glucose |
| E1 | NaCl |
| F1 | MgSO4 |
| G1 | KCl |
| H1 | NH4SO4 |
| A2 | K2HPO4 |
| B2 | KH2PO4 |
| C2 | MOPS |
| D2 | CaCl2 |
| E2 | Trace_Metals |

### Visual Layout

```
Column 1          Column 2
A1: Novel_Bio     A2: K2HPO4
B1: Yeast_Extract B2: KH2PO4
C1: Glycerol      C2: MOPS
D1: Glucose       D2: CaCl2
E1: NaCl          E2: Trace_Metals
F1: MgSO4
G1: KCl
H1: NH4SO4
```

### Preparation Notes

- **Volume requirements**: Calculate total volume needed for all samples
  - Each component will be used for multiple transfers
  - Add appropriate dead volume (typically 100-150 µL per component)
- **Plate type**: 96-well deep well plate (2 mL capacity per well)
- **Consistency**: Use the **same well map** for all runs to ensure reproducibility
- **Documentation**: Keep a record of reagent concentrations and preparation dates

## Plate Layout Randomization

The script generates a randomized triplicate layout where:
- Each sample gets exactly 3 replicates
- Replicates are **spread across the plate** (not grouped together)
- This helps control for positional effects during growth analysis

### Reproducibility

- Use the **same random seed** to generate identical layouts
- Default seed is `42`
- Change the seed with `--seed` to get different randomizations
- **Important**: Use the same seed for the same experiment to ensure consistency

## Troubleshooting

### Error: "Input file not found"
- Check that the CSV file path is correct
- Use absolute path if relative path doesn't work: `/full/path/to/file.csv`

### Error: "Need X wells but only 96 available"
- You have too many samples
- Maximum: 32 samples (32 × 3 replicates = 96 wells)
- Reduce the number of samples or split into multiple plates

### Error: "KeyError: 'ComponentName_uL'"
- Your CSV is missing a required component column
- Check that all 13 component columns are present
- Column names must match exactly (case-sensitive)

### Error parsing CSV
- Ensure CSV is properly formatted (comma-separated)
- Check for special characters or encoding issues
- Open CSV in a text editor to verify format

### Transfer array seems wrong
- Verify your CSV has the correct format
- Check that volumes are numeric (not text)
- Review the summary output for sample counts and transfer counts

## FAQ

### Q: Can I use a different number of replicates?
**A:** Currently the script is hardcoded for 3 replicates. To change this, modify the `NUM_REPLICATES` constant in the script.

### Q: What if I have fewer than 32 samples?
**A:** That's fine! The script will only use the wells needed. For example, 10 samples = 30 wells used.

### Q: Can I use a different reagent plate layout?
**A:** Yes, but you'll need to modify the `REAGENT_PLATE_MAP` dictionary in the script. Make sure to update the reagent plate preparation accordingly.

### Q: How do I know which wells my samples will be in?
**A:** Check the `destination_plate_layout` in the output JSON file. It maps each sample ID to its three destination wells.

### Q: Can I regenerate the same layout?
**A:** Yes! Use the same `--seed` value to get the identical randomized layout.

### Q: What if I need to add more components?
**A:** You'll need to:
1. Add the component to `COMPONENT_NAMES` in the script
2. Add a well mapping to `REAGENT_PLATE_MAP`
3. Update your CSV to include the new component column
4. Ensure your reagent plate has space for the new component

## Example Workflow

1. **Prepare your CSV file** with sample compositions
   ```bash
   # Your file: my_samples.csv
   ```

2. **Generate transfer array**
   ```bash
   python generate_transfer_array.py my_samples.csv --seed 42
   ```

3. **Review the output**
   ```bash
   # Check transfer_array_seed42.json
   # Review the summary printed to console
   ```

4. **Prepare reagent plate**
   - Use the well map from the output or this README
   - Add all 13 components to their designated wells
   - Calculate required volumes (including dead volume)

5. **Run the routine**
   - Open `ai_scientist_compound_plate_generation` routine
   - Paste the `transfer_array` from the JSON file
   - Execute the routine

6. **Analyze results**
   - Use absorbance data to calculate growth rates
   - Identify best-performing compositions
   - Iterate with new sample sets as needed

## Support

For issues or questions:
1. Check this README for common solutions
2. Review the troubleshooting section
3. Verify your CSV format matches the specification
4. Check that all required components are present

## Version

- **Version**: 1.0.0
- **Last Updated**: 2024
- **Compatible with**: `ai_scientist_compound_plate_generation` routine v0.0.1+
