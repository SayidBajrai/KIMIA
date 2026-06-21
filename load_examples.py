#!/usr/bin/env python3
"""KIMIA - Example Data Loader.

Creates demo projects with proteins, small molecules, and experiments in JSON
storage. Protein examples read sequences from sample_data/sequences/*.fasta and
copy PDB structures from sample_data/proteins/. Small-molecule examples copy
SDF files from sample_data/ligands/.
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
os.environ.setdefault("FLASK_APP", "kimia")

from kimia import create_app
from kimia.app.services.protein_parser import ProteinParser
from kimia.app.services.storage_service import StorageService
from kimia.app.services.compound_service import CompoundService
from kimia.app.services.chemistry_service import ChemistryService
from kimia.app.models import Compound

app = create_app()

SAMPLE_DIR = PROJECT_ROOT / "sample_data"
SEQUENCES_DIR = SAMPLE_DIR / "sequences"
PROTEINS_DIR = SAMPLE_DIR / "proteins"
LIGANDS_DIR = SAMPLE_DIR / "ligands"
MARKER_FILE = "example_projects_loaded.json"

EXAMPLE_PROJECT_NAMES = (
    "Lysozyme Structure & Stability Analysis",
    "Hemoglobin Oxygen-Binding Study",
    "GFP Fluorescence Engineering",
    "Caffeine Pharmacophore & Bioactivity",
    "Aspirin ADMET & Binding Profile",
    "Ibuprofen Conformer & NSAID Study",
)

PROTEIN_EXAMPLES = (
    {
        "name": EXAMPLE_PROJECT_NAMES[0],
        "description": (
            "Comprehensive analysis of Hen Egg White Lysozyme (PDB 1LYZ, UniProt P00698). "
            "Includes sequence analysis, thermal stability simulation, and mutation scanning."
        ),
        "fasta": SEQUENCES_DIR / "lysozyme.fasta",
        "structure": PROTEINS_DIR / "1LYZ.pdb",
        "entity": {
            "name": "Lysozyme C",
            "filename": "1LYZ.pdb",
            "file_format": "pdb",
            "uniprot_id": "P00698",
            "pdb_id": "1LYZ",
            "organism": "Gallus gallus",
            "molecule_type": "protein",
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
        "structure": PROTEINS_DIR / "1A3N.pdb",
        "entity": {
            "name": "Hemoglobin Beta Chain",
            "filename": "1A3N.pdb",
            "file_format": "pdb",
            "uniprot_id": "P68871",
            "pdb_id": "1A3N",
            "organism": "Homo sapiens",
            "molecule_type": "protein",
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
        "structure": PROTEINS_DIR / "1GFL.pdb",
        "entity": {
            "name": "Green Fluorescent Protein",
            "filename": "1GFL.pdb",
            "file_format": "pdb",
            "uniprot_id": "P42212",
            "pdb_id": "1GFL",
            "organism": "Aequorea victoria",
            "molecule_type": "protein",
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

MOLECULE_EXAMPLES = (
    {
        "name": EXAMPLE_PROJECT_NAMES[3],
        "description": (
            "Small-molecule study of caffeine (PubChem CID 2519): xanthine alkaloid "
            "descriptor profiling, aqueous solubility, and adenosine-receptor docking."
        ),
        "structure": LIGANDS_DIR / "caffeine.sdf",
        "entity": {
            "name": "Caffeine",
            "filename": "caffeine.sdf",
            "file_format": "sdf",
            "pubchem_cid": "2519",
            "formula": "C8H10N4O2",
            "molecule_type": "small_molecule",
            "molecular_weight": 194.19,
        },
        "experiments": [
            {
                "name": "Descriptor Analysis",
                "description": "Lipophilicity, polar surface area, and hydrogen-bond counts.",
                "experiment_type": "analysis",
                "results": {
                    "logp": -0.07,
                    "tpsa_angstrom2": 61.8,
                    "hbd": 0,
                    "hba": 4,
                    "rotatable_bonds": 0,
                    "summary": "Compact purine core with moderate polarity.",
                },
            },
            {
                "name": "Aqueous Solubility Estimate",
                "description": "Predicted water solubility at physiological pH.",
                "experiment_type": "simulation",
                "results": {
                    "log_s": -0.84,
                    "solubility_mg_ml": 21.6,
                    "ph": 7.4,
                    "summary": "Freely soluble at room temperature; no ionizable groups near pH 7.",
                },
            },
            {
                "name": "Adenosine A2A Docking",
                "description": "Rigid docking of caffeine into a homology A2A receptor model.",
                "experiment_type": "design",
                "results": {
                    "binding_affinity_kcal_mol": -6.8,
                    "key_interactions": ["N1-H bond acceptor", "stacking in binding pocket"],
                    "summary": "Fits the canonical adenosine antagonist pharmacophore.",
                },
            },
        ],
    },
    {
        "name": EXAMPLE_PROJECT_NAMES[4],
        "description": (
            "Acetylsalicylic acid (aspirin, PubChem CID 2244) ADMET screening, "
            "cyclooxygenase binding analysis, and metabolite stability."
        ),
        "structure": LIGANDS_DIR / "aspirin.sdf",
        "entity": {
            "name": "Aspirin",
            "filename": "aspirin.sdf",
            "file_format": "sdf",
            "pubchem_cid": "2244",
            "formula": "C9H8O4",
            "molecule_type": "small_molecule",
            "molecular_weight": 180.16,
        },
        "experiments": [
            {
                "name": "ADMET Screening",
                "description": "Absorption, distribution, metabolism, and toxicity flags.",
                "experiment_type": "analysis",
                "results": {
                    "caco2_permeability": "High",
                    "bbb_penetration": "Low",
                    "cyp_inhibition": "Minimal",
                    "ames_mutagenicity": "Negative",
                    "summary": "Oral bioavailability consistent with marketed NSAID profile.",
                },
            },
            {
                "name": "COX-2 Binding Model",
                "description": "Dock aspirin into cyclooxygenase-2 active site.",
                "experiment_type": "simulation",
                "results": {
                    "binding_affinity_kcal_mol": -7.4,
                    "acetylation_site": "Ser530",
                    "pose_rmsd_angstrom": 1.2,
                    "summary": "Acetyl group oriented toward catalytic serine.",
                },
            },
            {
                "name": "Salicylate Metabolite Pathway",
                "description": "Hydrolysis and Phase II conjugation of aspirin metabolites.",
                "experiment_type": "ai",
                "results": {
                    "primary_metabolites": ["Salicylic acid", "Salicyluric acid", "Gentisic acid"],
                    "half_life_hours": 0.25,
                    "summary": "Rapid esterase hydrolysis dominates systemic clearance.",
                },
            },
        ],
    },
    {
        "name": EXAMPLE_PROJECT_NAMES[5],
        "description": (
            "Ibuprofen (PubChem CID 3672) conformer ensemble, NSAID property comparison, "
            "and enantioselective binding to COX isoforms."
        ),
        "structure": LIGANDS_DIR / "ibuprofen.sdf",
        "entity": {
            "name": "Ibuprofen",
            "filename": "ibuprofen.sdf",
            "file_format": "sdf",
            "pubchem_cid": "3672",
            "formula": "C13H18O2",
            "molecule_type": "small_molecule",
            "molecular_weight": 206.28,
        },
        "experiments": [
            {
                "name": "Conformer Search",
                "description": "Low-energy rotamer ensemble for the propionic acid side chain.",
                "experiment_type": "simulation",
                "results": {
                    "conformers_found": 12,
                    "lowest_energy_kcal_mol": 0.0,
                    "energy_window_kcal_mol": 3.0,
                    "summary": "Aromatic ring and carboxylate adopt several bioactive poses.",
                },
            },
            {
                "name": "NSAID Property Comparison",
                "description": "Compare ibuprofen descriptors against aspirin and naproxen.",
                "experiment_type": "analysis",
                "results": {
                    "logp": 3.97,
                    "tpsa_angstrom2": 37.3,
                    "pka_carboxyl": 4.91,
                    "comparison": [
                        {"name": "Ibuprofen", "logp": 3.97},
                        {"name": "Aspirin", "logp": 1.19},
                        {"name": "Naproxen", "logp": 3.18},
                    ],
                    "summary": "More lipophilic than aspirin; similar to other arylpropionate NSAIDs.",
                },
            },
            {
                "name": "Enantiomer COX Selectivity",
                "description": "Predict S- vs R-enantiomer preference for COX-1 and COX-2.",
                "experiment_type": "design",
                "results": {
                    "s_enantiomer_cox1_ki_nm": 4.8,
                    "r_enantiomer_cox1_ki_nm": 1200.0,
                    "selectivity_ratio": 250,
                    "summary": "S-enantiomer is the pharmacologically active COX inhibitor.",
                },
            },
        ],
    },
)

EXAMPLES = PROTEIN_EXAMPLES + MOLECULE_EXAMPLES

# Compound-library seeds (small molecules with SMILES for the chemistry tools).
SEED_COMPOUNDS = (
    {"name": "Caffeine", "smiles": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C", "cas": "58-08-2", "pubchem_cid": "2519"},
    {"name": "Aspirin", "smiles": "CC(=O)Oc1ccccc1C(=O)O", "cas": "50-78-2", "pubchem_cid": "2244"},
    {"name": "Ibuprofen", "smiles": "CC(C)Cc1ccc(cc1)C(C)C(=O)O", "cas": "15687-27-1", "pubchem_cid": "3672"},
    {"name": "Paracetamol", "smiles": "CC(=O)Nc1ccc(O)cc1", "cas": "103-90-2", "pubchem_cid": "1983"},
    {"name": "Benzene", "smiles": "c1ccccc1", "cas": "71-43-2", "pubchem_cid": "241"},
)


def _read_primary_sequence(fasta_path: Path) -> str:
    """Return the first sequence from a FASTA file."""
    data = ProteinParser.parse_fasta(str(fasta_path))
    return data["sequences"][0]["sequence"]


def _copy_structure_to_uploads(structure_path: Path, upload_dir: Path) -> str | None:
    """Copy a structure file into instance/uploads and return the destination path."""
    if not structure_path.is_file():
        return None
    upload_dir.mkdir(parents=True, exist_ok=True)
    dest = upload_dir / structure_path.name
    shutil.copy2(structure_path, dest)
    return str(dest)


def _build_entity_record(example: dict, file_path: str | None, project_id: str) -> dict:
    """Build a protein/molecule storage record for an example project."""
    entity = dict(example["entity"])
    entity["file_path"] = file_path
    entity["project_id"] = project_id

    if example.get("fasta"):
        sequence = _read_primary_sequence(example["fasta"])
        entity["sequence"] = sequence
        entity["sequence_length"] = len(sequence)
        entity["molecular_weight"] = ProteinParser.estimate_molecular_weight(sequence)
    return entity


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
        print("  KIMIA - Loading Example Data")
        print("=" * 60)

        protein_count = 0
        molecule_count = 0

        for index, example in enumerate(EXAMPLES, start=1):
            kind = "molecule" if example.get("fasta") is None else "protein"
            print(f"\n[{index}/{len(EXAMPLES)}] {example['name']} ({kind})...")

            if kind == "protein" and not example["fasta"].is_file():
                raise FileNotFoundError(f"Missing FASTA: {example['fasta']}")

            structure_path = example["structure"]
            file_path = _copy_structure_to_uploads(structure_path, upload_dir)
            if file_path:
                print(f"    Structure: {structure_path.name} -> instance/uploads/")
            else:
                print(f"    [WARN] Structure not found: {structure_path}")

            project = StorageService.create(
                "projects",
                {"name": example["name"], "description": example["description"]},
            )
            entity = _build_entity_record(example, file_path, project["id"])
            stored = StorageService.create("proteins", entity)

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
                        "protein_id": stored["id"],
                    },
                )

            if kind == "protein":
                protein_count += 1
            else:
                molecule_count += 1

            print(
                f"    Created 1 {kind}, {len(example['experiments'])} experiments"
            )

        # Seed the compound library for the chemistry tools.
        print("\nSeeding compound library...")
        compound_count = 0
        for seed in SEED_COMPOUNDS:
            inchikey = ChemistryService.inchikey(seed["smiles"]) if ChemistryService.available() else None
            if inchikey and CompoundService.find_by_inchikey(inchikey):
                continue
            CompoundService.create(
                name=seed["name"],
                smiles=seed["smiles"],
                source="example",
                cas=seed.get("cas", ""),
                pubchem_cid=seed.get("pubchem_cid", ""),
            )
            compound_count += 1
        print(f"    Added {compound_count} compounds")

        marker_path = StorageService._get_data_dir() / MARKER_FILE
        marker_path.write_text('{"loaded": true}\n', encoding="utf-8")

        print("\n" + "=" * 60)
        print("  Example data loaded successfully!")
        print("=" * 60)
        counts = {
            entity: len(StorageService.list(entity))
            for entity in ("projects", "proteins", "experiments")
        }
        print(f"\n  Projects:         {counts['projects']}")
        print(f"  Proteins:         {protein_count}")
        print(f"  Small molecules:  {molecule_count}")
        print(f"  Experiments:      {counts['experiments']}")
        print(f"  Compounds:        {len(StorageService.list('compounds'))}")
        from kimia.app.services.settings_service import SettingsService

        port = SettingsService.get_port(app)
        print(f"\n  Open http://127.0.0.1:{port}/projects/ to explore.\n")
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

    # Remove seeded example compounds.
    for compound in StorageService.list(Compound.ENTITY_TYPE):
        if compound.get("source") == "example":
            StorageService.delete(Compound.ENTITY_TYPE, compound["id"])

    marker_path = StorageService._get_data_dir() / MARKER_FILE
    if marker_path.is_file():
        marker_path.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description="Load KIMIA example projects.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Remove existing example projects and reload.",
    )
    args = parser.parse_args()
    create_examples(force=args.force)


if __name__ == "__main__":
    main()
