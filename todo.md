# Sample Data & Example Projects

This directory contains sample data files and a loader script to populate the
Molecular platform with demonstration projects that showcase all features.

## Files

| Path                       | Description                                                     |
| -------------------------- | --------------------------------------------------------------- |
| load_examples.py           | Script that creates 3 demo projects with proteins & experiments |
| sequences/lysozyme.fasta   | Lysozyme C sequences (Hen + Human) - 129 residues               |
| sequences/hemoglobin.fasta | Hemoglobin beta + alpha chain sequences - 146 residues          |
| sequences/gfp.fasta        | Green Fluorescent Protein sequence - 238 residues               |
| proteins/                  | Placeholder for PDB structure files from RCSB                   |
| ligands/                   | Placeholder for ligand SDF/MOL2 files from PubChem              |

## Example Projects

### 1. Lysozyme Structure & Stability Analysis

- Protein: Lysozyme C - PDB 1LYZ, UniProt P00698
- 3 Experiments: sequence analysis, thermal stability, mutation scan

### 2. Hemoglobin Oxygen-Binding Study

- Protein: Hemoglobin Beta Chain - PDB 1A3N, UniProt P68871
- 4 Experiments: sequence analysis, E6V mutation, oxygen binding sim, AI analysis

### 3. GFP Fluorescence Engineering

- Protein: GFP - PDB 1GFL, UniProt P42212
- 4 Experiments: sequence analysis, brightness variants, spectral shifting, AI design

## How to Load

```bash
python load_examples.py
```

Use `--force` to replace existing example projects.

This populates instance/data/ with 3 projects, 3 proteins, 11 experiments.

## How to Add PDB Files

Download from RCSB: 1LYZ (Lysozyme), 1A3N (Hemoglobin), 1GFL (GFP)
Place .pdb files in sample_data/proteins/ for 3D viewer support.
