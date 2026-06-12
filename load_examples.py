#!/usr/bin/env python3
"""Molecular - Example Data Loader.

Creates 3 demo projects with proteins and experiments in JSON storage.
Reads sequences from sample_data/sequences/*.fasta and copies PDB structures
from sample_data/proteins/ into instance/uploads/ for 3D viewer support.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(str(PROJECT_ROOT))
os.environ.setdefault("FLASK_APP", "molecular")

from molecular import create_app
from molecular.app.services.protein_parser import ProteinParser
from molecular.app.services.storage_service import StorageService

app = create_app()

SAMPLE_DIR = PROJECT_ROOT / "sample_data"
SEQUENCES_DIR = SAMPLE_DIR / "sequences"
PROTEINS_DIR = SAMPLE_DIR / "proteins"
MARKER_FILE = "example_projects_loaded.json"

EXAMPLE_PROJECT_NAMES = (
    "Lysozyme Structure & Stability Analysis",
    "Hemoglobin Oxygen-Binding Study",
    "GFP Fluorescence Engineering",
)

EXAMPLES = (
    {
        "name": EXAMPLE_PROJECT_NAMES[0],
        "description": (
            "Comprehensive analysis of Hen Egg White Lysozyme (PDB 1LYZ, UniProt P00698). "
            "Includes sequence analysis, thermal stability simulation, and mutation scanning."
        ),
        "fasta": SEQUENCES_DIR / "lysozyme.fasta",
        "pdb": PROTEINS_DIR / "1LYZ.pdb",
        "protein": {
            "name": "Lysozyme C",
            "filename": "1LYZ.pdb",
            "uniprot_id": "P00698",
            "pdb_id": "1LYZ",
            "organism": "Gallus gallus",
        },
        "experiments": [
            {
                "name": "Sequence Analysis",
                "description": "Amino acid composition, molecular weight, and isoelectric point.",
                "experiment_type": "analysis",
                "results": {
                    "length": 129,
                    "molecular_weight_da": 14313.0,
                    "theoretical_pi": 9.32,
                    "composition": {"K": 6, "R": 11, "H": 1, "D": 7, "E": 2},
                    "summary": "Classic enzyme with high basic residue content.",
                },
            },
            {
                "name": "Thermal Stability Simulation",
                "description": "Molecular dynamics estimate of melting temperature.",
                "experiment_type": "simulation",
                "results": {
                    "tm_celsius": 72.4,
                    "stability_score": 0.87,
                    "method": "implicit solvent MD",
                    "summary": "Stable fold with cooperative unfolding above 70 C.",
                },
            },
            {
                "name": "Mutation Scan",
                "description": "In silico alanine scan of catalytic and structural residues.",
                "experiment_type": "design",
                "results": {
                    "top_mutations": [
                        {"position": 35, "wt": "D", "mut": "N", "ddg": -0.3},
                        {"position": 52, "wt": "D", "mut": "E", "ddg": 0.1},
                        {"position": 15, "wt": "H", "mut": "F", "ddg": 1.8},
                    ],
                    "summary": "Active-site Asp35 is most sensitive to substitution.",
                },
            },
        ],
    },
    {
        "name": EXAMPLE_PROJECT_NAMES[1],
        "description": (
            "Analysis of human hemoglobin beta chain (PDB 1A3N, UniProt P68871) "
            "including sickle-cell E6V mutation, oxygen binding, and AI variant scoring."
        ),
        "fasta": SEQUENCES_DIR / "hemoglobin.fasta",
        "pdb": PROTEINS_DIR / "1A3N.pdb",
        "protein": {
            "name": "Hemoglobin Beta Chain",
            "filename": "1A3N.pdb",
            "uniprot_id": "P68871",
            "pdb_id": "1A3N",
            "organism": "Homo sapiens",
        },
        "experiments": [
            {
                "name": "Sequence Analysis",
                "description": "Beta-chain sequence properties and charge distribution.",
                "experiment_type": "analysis",
                "results": {
                    "length": 147,
                    "theoretical_pi": 6.74,
                    "molecular_weight_da": 15867.0,
                    "summary": "Moderately acidic surface; heme-pocket residues conserved.",
                },
            },
            {
                "name": "Sickle Cell Mutation (E6V)",
                "description": "Model the pathogenic glutamate-to-valine substitution at position 6.",
                "experiment_type": "design",
                "results": {
                    "mutation": "E6V",
                    "disease": "Sickle Cell Anemia",
                    "aggregation_risk": "High",
                    "summary": "Hydrophobic patch promotes HbS polymerization under deoxygenation.",
                },
            },
            {
                "name": "Oxygen Binding Simulation",
                "description": "Cooperative oxygen binding curve from allosteric model.",
                "experiment_type": "simulation",
                "results": {
                    "hill_coefficient": 2.8,
                    "p50_mmhg": 26.0,
                    "summary": "Sigmoidal binding consistent with tetrameric cooperativity.",
                },
            },
            {
                "name": "AI Variant Analysis",
                "description": "AI-ranked clinically relevant hemoglobin variants.",
                "experiment_type": "ai",
                "results": {
                    "variants": [
                        {"name": "E6V", "clinical": "Sickle cell disease"},
                        {"name": "G16D", "clinical": "Hb Potomac"},
                        {"name": "E26K", "clinical": "Hb E"},
                        {"name": "C93Y", "clinical": "Methemoglobinemia"},
                    ],
                    "summary": "E6V remains the highest-impact structural variant.",
                },
            },
        ],
    },
    {
        "name": EXAMPLE_PROJECT_NAMES[2],
        "description": (
            "Engineering of Green Fluorescent Protein (PDB 1GFL, UniProt P42212) "
            "for enhanced brightness and spectral shifting."
        ),
        "fasta": SEQUENCES_DIR / "gfp.fasta",
        "pdb": PROTEINS_DIR / "1GFL.pdb",
        "protein": {
            "name": "Green Fluorescent Protein",
            "filename": "1GFL.pdb",
            "uniprot_id": "P42212",
            "pdb_id": "1GFL",
            "organism": "Aequorea victoria",
        },
        "experiments": [
            {
                "name": "GFP Sequence Analysis",
                "description": "Beta-barrel fold analysis and chromophore-forming residues.",
                "experiment_type": "analysis",
                "results": {
                    "length": 238,
                    "theoretical_pi": 5.67,
                    "fold": "beta-barrel",
                    "chromophore_residues": ["Ser65", "Tyr66", "Gly67"],
                    "summary": "Internal chromophore formed by autocatalytic cyclization.",
                },
            },
            {
                "name": "Brightness Variants",
                "description": "Compare engineered GFP variants for photostability and brightness.",
                "experiment_type": "design",
                "results": {
                    "variants": [
                        {"name": "EGFP", "mutations": ["F64L", "S65T"], "brightness": "35x wt"},
                        {"name": "sfGFP", "mutations": ["folding mutations"], "brightness": "45x wt"},
                        {"name": "AvGFP", "mutations": [], "brightness": "1x wt"},
                    ],
                    "summary": "S65T is the key mutation for enhanced green emission.",
                },
            },
            {
                "name": "Spectral Shifting",
                "description": "Simulate emission wavelength shifts for color variants.",
                "experiment_type": "simulation",
                "results": {
                    "variants": [
                        {"name": "EGFP", "excitation_nm": 488, "emission_nm": 507},
                        {"name": "EYFP", "excitation_nm": 514, "emission_nm": 527},
                        {"name": "EBFP", "excitation_nm": 383, "emission_nm": 448},
                    ],
                    "summary": "T203Y/Y145F mutations shift emission toward yellow.",
                },
            },
            {
                "name": "AI Far-Red Design",
                "description": "AI-proposed mutations for far-red shifted GFP variants.",
                "experiment_type": "ai",
                "results": {
                    "proposed_mutations": ["T203Y", "S65G", "Y66W"],
                    "predicted_emission_nm": "580-600",
                    "confidence": 0.72,
                    "summary": "Chromophore environment tuning may extend emission into far-red.",
                },
            },
        ],
    },
)


def _read_primary_sequence(fasta_path: Path) -> str:
    """Return the first sequence from a FASTA file."""
    data = ProteinParser.parse_fasta(str(fasta_path))
    return data["sequences"][0]["sequence"]


def _copy_structure_to_uploads(pdb_path: Path, upload_dir: Path) -> str | None:
    """Copy a PDB file into instance/uploads and return the destination path."""
    if not pdb_path.is_file():
        return None
    upload_dir.mkdir(parents=True, exist_ok=True)
    dest = upload_dir / pdb_path.name
    shutil.copy2(pdb_path, dest)
    return str(dest)


def _examples_already_loaded() -> bool:
    """Return True if example projects are already present."""
    projects = StorageService.list("projects")
    loaded_names = {p.get("name") for p in projects}
    return all(name in loaded_names for name in EXAMPLE_PROJECT_NAMES)


def create_examples(force: bool = False) -> bool:
    """Load example projects. Returns True if data was created."""
    with app.app_context():
        if _examples_already_loaded() and not force:
            print("Example projects already loaded. Use --force to reload.")
            return False

        if force:
            _clear_example_data()

        upload_dir = Path(app.instance_path) / "uploads"
        print("=" * 60)
        print("  Molecular - Loading Example Data")
        print("=" * 60)

        for index, example in enumerate(EXAMPLES, start=1):
            print(f"\n[{index}/{len(EXAMPLES)}] {example['name']}...")

            if not example["fasta"].is_file():
                raise FileNotFoundError(f"Missing FASTA: {example['fasta']}")

            sequence = _read_primary_sequence(example["fasta"])
            file_path = _copy_structure_to_uploads(example["pdb"], upload_dir)
            if file_path:
                print(f"    PDB: {example['pdb'].name} -> instance/uploads/")
            else:
                print(f"    [WARN] PDB not found: {example['pdb']} (3D viewer unavailable)")

            project = StorageService.create(
                "projects",
                {"name": example["name"], "description": example["description"]},
            )
            protein_data = {
                **example["protein"],
                "file_format": "pdb",
                "file_path": file_path,
                "sequence": sequence,
                "sequence_length": len(sequence),
                "molecular_weight": ProteinParser.estimate_molecular_weight(sequence),
                "project_id": project["id"],
            }
            protein = StorageService.create("proteins", protein_data)

            for exp in example["experiments"]:
                StorageService.create(
                    "experiments",
                    {
                        "name": exp["name"],
                        "description": exp.get("description", ""),
                        "experiment_type": exp["experiment_type"],
                        "status": "completed",
                        "progress": 100.0,
                        "results": exp["results"],
                        "project_id": project["id"],
                        "protein_id": protein["id"],
                    },
                )

            print(
                f"    Created 1 protein, {len(example['experiments'])} experiments"
            )

        marker_path = StorageService._get_data_dir() / MARKER_FILE
        marker_path.write_text('{"loaded": true}\n', encoding="utf-8")

        print("\n" + "=" * 60)
        print("  Example data loaded successfully!")
        print("=" * 60)
        counts = {
            entity: len(StorageService.list(entity))
            for entity in ("projects", "proteins", "experiments")
        }
        print(f"\n  Projects:    {counts['projects']}")
        print(f"  Proteins:    {counts['proteins']}")
        print(f"  Experiments: {counts['experiments']}")
        print("\n  Open http://127.0.0.1:5111/projects/ to explore.\n")
        return True


def _clear_example_data() -> None:
    """Remove previously loaded example projects and related entities."""
    projects = StorageService.list("projects")
    example_ids = {
        p["id"] for p in projects if p.get("name") in EXAMPLE_PROJECT_NAMES
    }
    if not example_ids:
        return

    for entity in ("experiments", "proteins", "projects"):
        for item in StorageService.list(entity):
            if item.get("project_id") in example_ids or item.get("id") in example_ids:
                if entity == "proteins":
                    file_path = item.get("file_path")
                    if file_path and os.path.isfile(file_path):
                        os.remove(file_path)
                StorageService.delete(entity, item["id"])

    marker_path = StorageService._get_data_dir() / MARKER_FILE
    if marker_path.is_file():
        marker_path.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description="Load Molecular example projects.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Remove existing example projects and reload.",
    )
    args = parser.parse_args()
    create_examples(force=args.force)


if __name__ == "__main__":
    main()
