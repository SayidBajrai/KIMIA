"""
Protein File Parser
~~~~~~~~~~~~~~~~~~~

Extracts sequences and metadata from PDB, mmCIF, and FASTA files using
Biopython.  Returns structured dicts that can be stored in the Protein model.
"""

import os
import re
from typing import Any


class ProteinParser:
    """Parse molecular structure files and return metadata + sequence."""

    @staticmethod
    def parse_pdb(filepath: str) -> dict[str, Any]:
        """Parse a PDB file and return extracted metadata."""
        from Bio.PDB import PDBParser

        parser = PDBParser(QUIET=True)
        structure = parser.get_structure("protein", filepath)

        model = structure[0]
        chains = []
        full_sequence = []
        chain_count = 0
        residue_count = 0

        for chain in model:
            chain_id = chain.get_id()
            chain_seq = []
            for residue in chain:
                if residue.get_id()[0] == " ":
                    try:
                        chain_seq.append(
                            residue.get_resname()
                        )
                        residue_count += 1
                    except Exception:
                        pass
            if chain_seq:
                chains.append({"id": chain_id, "residues": len(chain_seq)})
                full_sequence.append(f">{chain_id}\n{''.join(chain_seq)}")
                chain_count += 1

        # Try to get PDB ID from filename
        pdb_id = None
        base = os.path.basename(filepath)
        match = re.match(r"^([A-Za-z0-9]{4})", base)
        if match:
            pdb_id = match.group(1).upper()

        return {
            "format": "pdb",
            "pdb_id": pdb_id,
            "chain_count": chain_count,
            "residue_count": residue_count,
            "chains": chains,
            "filepath": filepath,
        }

    @staticmethod
    def parse_fasta(filepath: str) -> dict[str, Any]:
        """Parse a FASTA file and return sequence metadata."""
        from Bio import SeqIO

        records = list(SeqIO.parse(filepath, "fasta"))
        if not records:
            raise ValueError("No sequences found in FASTA file.")

        sequences = []
        total_length = 0
        for rec in records:
            seq_str = str(rec.seq)
            sequences.append({
                "id": rec.id,
                "description": rec.description,
                "sequence": seq_str,
                "length": len(seq_str),
            })
            total_length += len(seq_str)

        return {
            "format": "fasta",
            "record_count": len(records),
            "total_length": total_length,
            "sequences": sequences,
            "filepath": filepath,
        }

    @staticmethod
    def parse_mmcif(filepath: str) -> dict[str, Any]:
        """Parse an mmCIF file and return extracted metadata."""
        from Bio.PDB.MMCIFParser import MMCIFParser

        parser = MMCIFParser(QUIET=True)
        structure = parser.get_structure("protein", filepath)

        model = structure[0]
        chains = []
        chain_count = 0
        residue_count = 0

        for chain in model:
            chain_id = chain.get_id()
            chain_seq = []
            for residue in chain:
                if residue.get_id()[0] == " ":
                    chain_seq.append(residue.get_resname())
                    residue_count += 1
            if chain_seq:
                chains.append({"id": chain_id, "residues": len(chain_seq)})
                chain_count += 1

        return {
            "format": "mmcif",
            "chain_count": chain_count,
            "residue_count": residue_count,
            "chains": chains,
            "filepath": filepath,
        }

    @staticmethod
    def extract_sequence(filepath: str, file_format: str) -> str | None:
        """Extract the amino-acid sequence (1-letter codes) from a file.

        Returns ``None`` if the format is not supported for sequence extraction.
        """
        if file_format == "fasta":
            data = ProteinParser.parse_fasta(filepath)
            if data["sequences"]:
                return data["sequences"][0]["sequence"]
            return None
        elif file_format == "pdb":
            from Bio.PDB import PDBParser, Polypeptide

            parser = PDBParser(QUIET=True)
            structure = parser.get_structure("protein", filepath)
            seq = ""
            for chain in structure[0]:
                for residue in chain:
                    if residue.get_id()[0] == " ":
                        three = residue.get_resname()
                        try:
                            one = Polypeptide.three_to_one(three)
                            seq += one
                        except KeyError:
                            seq += "X"
            return seq if seq else None
        elif file_format == "mmcif":
            from Bio.PDB.MMCIFParser import MMCIFParser
            from Bio.PDB import Polypeptide

            parser = MMCIFParser(QUIET=True)
            structure = parser.get_structure("protein", filepath)
            seq = ""
            for chain in structure[0]:
                for residue in chain:
                    if residue.get_id()[0] == " ":
                        three = residue.get_resname()
                        try:
                            one = Polypeptide.three_to_one(three)
                            seq += one
                        except KeyError:
                            seq += "X"
            return seq if seq else None
        return None

    @staticmethod
    def estimate_molecular_weight(sequence: str) -> float:
        """Estimate molecular weight (Da) from a 1-letter amino-acid sequence."""
        weights = {
            "A": 89.09, "R": 174.20, "N": 132.12, "D": 133.10, "C": 121.15,
            "Q": 146.15, "E": 147.13, "G": 75.07, "H": 155.16, "I": 131.18,
            "L": 131.18, "K": 146.19, "M": 149.21, "F": 165.19, "P": 115.13,
            "S": 105.09, "T": 119.12, "W": 204.23, "Y": 181.19, "V": 117.15,
        }
        total = 0.0
        for aa in sequence.upper():
            total += weights.get(aa, 110.0)
        return round(total, 2)

    @staticmethod
    def _three_to_one(three_letter_seq: str) -> str:
        """Convert 3-letter amino-acid codes to 1-letter codes."""
        from Bio.PDB import Polypeptide

        mapping = {
            "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
            "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
            "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
            "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
        }
        result = ""
        for code in three_letter_seq:
            result += mapping.get(code, "X")
        return result

