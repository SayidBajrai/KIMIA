"""
Analysis Service
~~~~~~~~~~~~~~~~

Provides sequence and structural analysis operations:
- Amino acid composition
- Molecular weight
- Theoretical pI
- Secondary structure propensity
- Hydrophobicity profiles
- Contact map generation (placeholder)
"""

from typing import Any


class AnalysisService:
    """Sequence and structural analysis for proteins."""

    # Amino acid property tables
    HYDROPHOBICITY: dict[str, float] = {
        "I": 4.5, "V": 4.2, "L": 3.8, "F": 2.8, "C": 2.5,
        "M": 1.9, "A": 1.8, "G": -0.4, "T": -0.7, "S": -0.8,
        "W": -0.9, "Y": -1.3, "P": -1.6, "H": -3.2, "E": -3.5,
        "Q": -3.5, "D": -3.5, "N": -3.5, "K": -3.9, "R": -4.5,
    }

    MOLECULAR_WEIGHT: dict[str, float] = {
        "A": 89.09, "R": 174.20, "N": 132.12, "D": 133.10, "C": 121.15,
        "Q": 146.15, "E": 147.13, "G": 75.07, "H": 155.16, "I": 131.18,
        "L": 131.18, "K": 146.19, "M": 149.21, "F": 165.19, "P": 115.13,
        "S": 105.09, "T": 119.12, "W": 204.23, "Y": 181.19, "V": 117.15,
    }

    PKA_VALUES: dict[str, float] = {
        "C": 8.14, "D": 3.71, "E": 4.15, "H": 6.04,
        "K": 10.67, "R": 12.10, "Y": 10.46,
    }

    SECONDARY_STRUCTURE_PROPENSITY: dict[str, dict[str, float]] = {
        "helix": {
            "A": 1.45, "R": 0.79, "N": 0.73, "D": 0.98, "C": 0.77,
            "Q": 1.17, "E": 1.53, "G": 0.53, "H": 1.24, "I": 1.14,
            "L": 1.34, "K": 1.07, "M": 1.20, "F": 1.12, "P": 0.59,
            "S": 0.79, "T": 0.82, "W": 1.14, "Y": 0.74, "V": 0.91,
        },
        "sheet": {
            "A": 0.97, "R": 0.90, "N": 0.65, "D": 0.80, "C": 1.30,
            "Q": 0.98, "E": 0.26, "G": 0.81, "H": 0.71, "I": 1.45,
            "L": 1.22, "K": 0.74, "M": 1.67, "F": 1.28, "P": 0.62,
            "S": 0.72, "T": 1.21, "W": 1.19, "Y": 1.45, "V": 1.49,
        },
        "turn": {
            "A": 0.80, "R": 0.85, "N": 1.42, "D": 1.04, "C": 0.81,
            "Q": 0.84, "E": 0.68, "G": 1.64, "H": 0.81, "I": 0.60,
            "L": 0.55, "K": 0.88, "M": 0.60, "F": 0.59, "P": 1.52,
            "S": 1.43, "T": 1.05, "W": 0.82, "Y": 1.05, "V": 0.66,
        },
    }

    @staticmethod
    def aa_composition(sequence: str) -> dict[str, int]:
        """Count each amino acid in the sequence."""
        comp: dict[str, int] = {}
        for aa in sequence.upper():
            comp[aa] = comp.get(aa, 0) + 1
        return dict(sorted(comp.items()))

    @staticmethod
    def compute_molecular_weight(sequence: str) -> float:
        """Estimate molecular weight in Daltons."""
        seq = sequence.upper()
        total = sum(AnalysisService.MOLECULAR_WEIGHT.get(aa, 110.0) for aa in seq)
        return round(total, 2)

    @staticmethod
    def compute_theoretical_pi(sequence: str) -> float:
        """Estimate the theoretical isoelectric point (pI).

        Uses a simplified charge-state model.  For a more accurate value
        use a dedicated tool like Biopython's ``IsoelectricPoint``.
        """
        seq = sequence.upper()
        n_terminus_pka = 8.0
        c_terminus_pka = 3.1

        def net_charge(ph: float) -> float:
            charge = 0.0
            # N-terminus
            charge += 1.0 / (1.0 + 10 ** (ph - n_terminus_pka))
            # C-terminus
            charge -= 1.0 / (1.0 + 10 ** (c_terminus_pka - ph))
            # Side chains
            for aa in seq:
                if aa in AnalysisService.PKA_VALUES:
                    pka = AnalysisService.PKA_VALUES[aa]
                    if aa in ("K", "R", "H"):
                        charge += 1.0 / (1.0 + 10 ** (ph - pka))
                    else:
                        charge -= 1.0 / (1.0 + 10 ** (pka - ph))
            return charge

        # Binary search for the pH where net charge is near zero
        low, high = 0.0, 14.0
        for _ in range(50):
            mid = (low + high) / 2.0
            if net_charge(mid) > 0:
                low = mid
            else:
                high = mid
        return round(mid, 2)


    @staticmethod
    def hydrophobicity_profile(sequence: str, window: int = 5) -> list[dict[str, Any]]:
        """Compute a sliding-window hydrophobicity profile.

        Returns a list of dicts: ``[{"position": 0, "score": 1.2}, ...]``
        """
        seq = sequence.upper()
        profile = []
        half = window // 2
        for i in range(len(seq)):
            start = max(0, i - half)
            end = min(len(seq), i + half + 1)
            window_scores = [
                AnalysisService.HYDROPHOBICITY.get(aa, 0.0)
                for aa in seq[start:end]
            ]
            avg = sum(window_scores) / len(window_scores) if window_scores else 0.0
            profile.append({"position": i, "score": round(avg, 3)})
        return profile

    @staticmethod
    def secondary_structure_propensity(sequence: str) -> dict[str, float]:
        """Return average propensity scores for helix/sheet/turn."""
        seq = sequence.upper()
        helix_scores = []
        sheet_scores = []
        turn_scores = []
        for aa in seq:
            if aa in AnalysisService.SECONDARY_STRUCTURE_PROPENSITY["helix"]:
                helix_scores.append(
                    AnalysisService.SECONDARY_STRUCTURE_PROPENSITY["helix"][aa]
                )
                sheet_scores.append(
                    AnalysisService.SECONDARY_STRUCTURE_PROPENSITY["sheet"][aa]
                )
                turn_scores.append(
                    AnalysisService.SECONDARY_STRUCTURE_PROPENSITY["turn"][aa]
                )
        return {
            "helix": round(sum(helix_scores) / len(helix_scores), 3) if helix_scores else 0.0,
            "sheet": round(sum(sheet_scores) / len(sheet_scores), 3) if sheet_scores else 0.0,
            "turn": round(sum(turn_scores) / len(turn_scores), 3) if turn_scores else 0.0,
        }

    @staticmethod
    def calculate_rmsd(coords_a: list[list[float]], coords_b: list[list[float]]) -> float:
        """Calculate Root Mean Square Deviation between two coordinate sets.

        Uses Biopython's Superimposer for optimal alignment.
        Both inputs should be lists of [x, y, z] coordinates.
        Returns RMSD in Angstroms.
        """
        import numpy as np
        from Bio.PDB import Superimposer

        a = np.array(coords_a)
        b = np.array(coords_b)

        sup = Superimposer()
        sup.set_atoms([])  # We handle atoms externally
        sup._rotran = None

        # Center
        ca = a.mean(axis=0)
        cb = b.mean(axis=0)
        a_centered = a - ca
        b_centered = b - cb

        # Compute optimal rotation via SVD
        h = a_centered.T @ b_centered
        u, _, vt = np.linalg.svd(h)
        r = vt.T @ u.T
        if np.linalg.det(r) < 0:
            vt[-1] *= -1
            r = vt.T @ u.T

        # Apply
        b_aligned = b_centered @ r.T
        diff = a_centered - b_aligned
        rmsd = np.sqrt(np.mean(np.sum(diff ** 2, axis=1)))
        return round(float(rmsd), 3)

    @staticmethod
    def calculate_rmsf(trajectory: list[list[list[float]]]) -> list[dict[str, Any]]:
        """Calculate Root Mean Square Fluctuation per residue from a trajectory.

        *trajectory* is a list of frames, each frame being a list of
        [x, y, z] coordinates for each residue.
        Returns a list of ``{"position": int, "rmsf": float}`` dicts.
        """
        import numpy as np

        frames = np.array(trajectory)  # (n_frames, n_atoms, 3)
        mean_pos = frames.mean(axis=0)  # (n_atoms, 3)
        diffs = frames - mean_pos  # (n_frames, n_atoms, 3)
        sq_diffs = diffs ** 2
        msf = sq_diffs.mean(axis=0).sum(axis=1)  # (n_atoms,)
        rmsf = np.sqrt(msf)
        return [
            {"position": i, "rmsf": round(float(rmsf[i]), 3)}
            for i in range(len(rmsf))
        ]

    @staticmethod
    def calculate_contact_map(
        coords: list[list[float]], cutoff: float = 8.0
    ) -> list[dict[str, Any]]:
        """Generate a residue-residue contact map from 3D coordinates.

        *coords* is a list of [x, y, z] positions (one per residue).
        *cutoff* is the distance threshold in Angstroms.
        Returns a list of ``{"resi": int, "resj": int, "distance": float}``
        for pairs within the cutoff.
        """
        import numpy as np

        c = np.array(coords)
        n = len(c)
        contacts = []
        for i in range(n):
            for j in range(i + 3, n):  # Skip i+1, i+2 (bonded neighbours)
                dist = float(np.linalg.norm(c[i] - c[j]))
                if dist <= cutoff:
                    contacts.append({
                        "resi": i,
                        "resj": j,
                        "distance": round(dist, 2),
                    })
        return contacts

    @staticmethod
    def extract_ca_coordinates(filepath: str, file_format: str) -> list[list[float]]:
        """Extract C-alpha coordinates from a PDB or mmCIF file.

        Returns a list of [x, y, z] lists, one per residue.
        """
        if file_format == "pdb":
            from Bio.PDB import PDBParser
            parser = PDBParser(QUIET=True)
        elif file_format == "mmcif":
            from Bio.PDB.MMCIFParser import MMCIFParser
            parser = MMCIFParser(QUIET=True)
        else:
            return []

        structure = parser.get_structure("protein", filepath)
        coords = []
        for chain in structure[0]:
            for residue in chain:
                if residue.get_id()[0] == " " and "CA" in residue:
                    ca = residue["CA"]
                    coords.append([float(ca.get_vector()[0]),
                                   float(ca.get_vector()[1]),
                                   float(ca.get_vector()[2])])
        return coords

    @staticmethod
    def full_analysis(sequence: str) -> dict[str, Any]:
        """Run all analyses on a sequence and return a combined result."""
        return {
            "length": len(sequence),
            "composition": AnalysisService.aa_composition(sequence),
            "molecular_weight": AnalysisService.compute_molecular_weight(sequence),
            "theoretical_pi": AnalysisService.compute_theoretical_pi(sequence),
            "hydrophobicity": AnalysisService.hydrophobicity_profile(sequence),
            "secondary_structure": AnalysisService.secondary_structure_propensity(sequence),
            "charge_at_ph7": round(
                sum(1 for aa in sequence.upper() if aa in ("K", "R")) -
                sum(1 for aa in sequence.upper() if aa in ("D", "E")),
                0,
            ),
        }
