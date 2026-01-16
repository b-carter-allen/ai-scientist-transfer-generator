#!/usr/bin/env python3
"""
AI Scientist Transfer Array Generator

Processes CSV files with sample compositions and generates transfer arrays
for the ai_scientist_compound_plate_generation routine.

Usage:
    python generate_transfer_array.py input.csv [--seed SEED] [--output OUTPUT.json]
"""

import csv
import json
import random
import argparse
from pathlib import Path
from typing import Dict, List, Tuple

# =============================================================================
# CONFIGURATION
# =============================================================================

NUM_REPLICATES = 3
DEFAULT_RANDOM_SEED = 42

# Reagent plate well mapping (96-well deep well plate)
# Column 1: First 8 components (A1-H1)
# Column 2: Remaining 5 components (A2-E2)
REAGENT_PLATE_MAP = {
    "Novel_Bio": "A1",
    "Yeast_Extract": "B1",
    "Glycerol": "C1",
    "Glucose": "D1",
    "NaCl": "E1",
    "MgSO4": "F1",
    "KCl": "G1",
    "NH4SO4": "H1",
    "K2HPO4": "A2",
    "KH2PO4": "B2",
    "MOPS": "C2",
    "CaCl2": "D2",
    "Trace_Metals": "E2",
}

# Component names as they appear in CSV (with _uL suffix)
COMPONENT_NAMES = [
    "Novel_Bio",
    "Yeast_Extract",
    "Glycerol",
    "Glucose",
    "NaCl",
    "MgSO4",
    "KCl",
    "NH4SO4",
    "K2HPO4",
    "KH2PO4",
    "MOPS",
    "CaCl2",
    "Trace_Metals",
]


# =============================================================================
# FUNCTIONS
# =============================================================================


def parse_sample_csv(csv_path: Path) -> List[Dict]:
    """Parse CSV file with sample compositions.

    Expected format:
    - First column: Sample_ID
    - Subsequent columns: ComponentName_uL (e.g., Novel_Bio_uL, Yeast_Extract_uL)
    - Last column: Total_uL

    Returns list of sample dictionaries with component volumes.
    """
    samples = []

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sample = {
                "sample_id": row["Sample_ID"],
                "components": {},
            }

            # Extract volumes for each component
            for component in COMPONENT_NAMES:
                col_name = f"{component}_uL"
                if col_name in row:
                    volume = float(row[col_name]) if row[col_name] else 0.0
                    sample["components"][component] = volume

            samples.append(sample)

    return samples


def generate_randomized_layout(
    num_samples: int, num_replicates: int = NUM_REPLICATES, seed: int = None
) -> Dict[int, List[str]]:
    """Generate randomized destination well assignments.

    Creates triplicate layout where each sample gets num_replicates wells
    randomly distributed across the 96-well plate.

    Args:
        num_samples: Number of unique samples
        num_replicates: Number of replicates per sample (default: 3)
        seed: Random seed for reproducibility

    Returns:
        Dictionary mapping sample index to list of destination wells
    """
    if seed is not None:
        random.seed(seed)

    total_wells_needed = num_samples * num_replicates

    # Generate all 96 possible well positions
    rows = "ABCDEFGH"
    cols = range(1, 13)
    all_wells = [f"{r}{c}" for r in rows for c in cols]

    if total_wells_needed > len(all_wells):
        raise ValueError(
            f"Need {total_wells_needed} wells but only {len(all_wells)} available"
        )

    # Shuffle all wells
    wells_to_assign = all_wells[:total_wells_needed]
    random.shuffle(wells_to_assign)

    # Assign wells to samples
    sample_wells = {}
    for sample_idx in range(num_samples):
        start_idx = sample_idx * num_replicates
        sample_wells[sample_idx] = wells_to_assign[start_idx : start_idx + num_replicates]

    return sample_wells


def generate_transfer_array(
    samples: List[Dict], layout: Dict[int, List[str]], reagent_map: Dict[str, str]
) -> List[List]:
    """Generate transfer array from samples and layout.

    For each sample in triplicate:
    - For each component with volume > 0:
      - Get source well from reagent plate map
      - Get destination well from randomized layout
      - Add transfer: [source_well, dest_well, volume]

    Args:
        samples: List of sample dictionaries with components
        layout: Dictionary mapping sample index to destination wells
        reagent_map: Dictionary mapping component names to reagent plate wells

    Returns:
        List of transfers: [[source_well, dest_well, volume_uL], ...]
    """
    transfer_array = []

    for sample_idx, sample in enumerate(samples):
        dest_wells = layout[sample_idx]

        # For each replicate
        for replicate_idx, dest_well in enumerate(dest_wells):
            # For each component
            for component, volume in sample["components"].items():
                if volume > 0:
                    source_well = reagent_map[component]
                    transfer_array.append([source_well, dest_well, volume])

    return transfer_array


def export_transfer_array(
    transfer_array: List[List],
    reagent_map: Dict[str, str],
    destination_layout: Dict[int, List[str]],
    samples: List[Dict],
    seed: int,
    output_path: Path = None,
) -> str:
    """Export transfer array to JSON format.

    Args:
        transfer_array: List of transfers
        reagent_map: Reagent plate well mapping
        destination_layout: Destination plate layout
        samples: Original sample data
        seed: Random seed used
        output_path: Optional path to write JSON file

    Returns:
        JSON string representation
    """
    output = {
        "transfer_array": transfer_array,
        "reagent_plate_map": reagent_map,
        "destination_plate_layout": {
            sample["sample_id"]: destination_layout[idx]
            for idx, sample in enumerate(samples)
        },
        "metadata": {
            "num_samples": len(samples),
            "num_replicates": NUM_REPLICATES,
            "random_seed": seed,
            "total_transfers": len(transfer_array),
        },
    }

    json_str = json.dumps(output, indent=2)

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(json_str)
        print(f"✓ Transfer array written to: {output_path}")

    return json_str


def print_summary(
    samples: List[Dict],
    transfer_array: List[List],
    reagent_map: Dict[str, str],
    destination_layout: Dict[int, List[str]],
):
    """Print summary of generated transfer array."""
    print("\n" + "=" * 60)
    print("TRANSFER ARRAY GENERATION SUMMARY")
    print("=" * 60)
    print(f"Number of samples: {len(samples)}")
    print(f"Number of replicates per sample: {NUM_REPLICATES}")
    print(f"Total destination wells: {len(samples) * NUM_REPLICATES}")
    print(f"Total transfers: {len(transfer_array)}")
    print("\nReagent Plate Map:")
    for component, well in sorted(reagent_map.items()):
        print(f"  {well}: {component}")
    print("\nSample Layout (first 5 samples):")
    for idx in range(min(5, len(samples))):
        sample_id = samples[idx]["sample_id"]
        wells = destination_layout[idx]
        print(f"  {sample_id}: {', '.join(wells)}")
    if len(samples) > 5:
        print(f"  ... ({len(samples) - 5} more samples)")
    print("=" * 60 + "\n")


# =============================================================================
# MAIN
# =============================================================================


def main():
    parser = argparse.ArgumentParser(
        description="Generate transfer arrays from CSV sample compositions"
    )
    parser.add_argument(
        "input_csv",
        type=Path,
        help="Path to CSV file with sample compositions",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_RANDOM_SEED,
        help=f"Random seed for plate layout (default: {DEFAULT_RANDOM_SEED})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output JSON file path (default: transfer_array_SEED.json)",
    )

    args = parser.parse_args()

    # Validate input file
    if not args.input_csv.exists():
        print(f"Error: Input file not found: {args.input_csv}")
        return 1

    # Generate output filename if not provided
    if args.output is None:
        args.output = args.input_csv.parent / f"transfer_array_seed{args.seed}.json"

    print(f"Processing: {args.input_csv}")
    print(f"Random seed: {args.seed}")
    print(f"Output file: {args.output}")

    # Parse CSV
    try:
        samples = parse_sample_csv(args.input_csv)
        print(f"✓ Parsed {len(samples)} samples")
    except Exception as e:
        print(f"Error parsing CSV: {e}")
        return 1

    # Generate randomized layout
    try:
        layout = generate_randomized_layout(len(samples), NUM_REPLICATES, args.seed)
        print(f"✓ Generated randomized triplicate layout")
    except Exception as e:
        print(f"Error generating layout: {e}")
        return 1

    # Generate transfer array
    try:
        transfer_array = generate_transfer_array(samples, layout, REAGENT_PLATE_MAP)
        print(f"✓ Generated {len(transfer_array)} transfers")
    except Exception as e:
        print(f"Error generating transfer array: {e}")
        return 1

    # Export to JSON
    try:
        export_transfer_array(
            transfer_array, REAGENT_PLATE_MAP, layout, samples, args.seed, args.output
        )
    except Exception as e:
        print(f"Error exporting JSON: {e}")
        return 1

    # Print summary
    print_summary(samples, transfer_array, REAGENT_PLATE_MAP, layout)

    print("✓ Generation complete!")
    print(f"\nNext steps:")
    print(f"1. Review the transfer array in: {args.output}")
    print(f"2. Prepare reagent plate using the well map above")
    print(f"3. Copy the 'transfer_array' from the JSON into the routine input")
    print(f"4. Run the ai_scientist_compound_plate_generation routine")

    return 0


if __name__ == "__main__":
    exit(main())
