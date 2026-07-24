#!/usr/bin/env python3
"""
Code-generated 2D axisymmetric S-ALE impact demonstrator for LS-DYNA.

Concept:
    A generic high-speed ovoid penetrator impacts a three-layer,
    impedance-graded target. Projectile, target layers and background
    are all represented as S-ALE multi-material groups. No explicit
    ALE node/element connectivity is written by Python or by the user.

Units:
    mm - ms - g - N - MPa

Important:
    This is a transparent concept/education deck. Material parameters
    are illustrative engineering assumptions and are not a certified
    ballistic material dataset.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Case:
    velocity: float = 1200.0       # mm/ms = m/s
    end_time: float = 0.040        # ms
    d3plot_dt: float = 0.00025     # ms
    radial_dx: float = 0.25        # mm in the impact corridor
    axial_dx: float = 0.25         # mm in the impact corridor
    projectile_radius: float = 3.0
    projectile_half_length: float = 8.5
    projectile_center_y: float = -11.5
    target_radius: float = 10.0
    layer_1_t: float = 4.0
    layer_2_t: float = 4.0
    layer_3_t: float = 10.0


def f(value: float | int | str) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, int):
        return str(value)
    return f"{value:.9g}"


def csv(*values: float | int | str) -> str:
    return ",".join(f(v) for v in values)


def kw_field(value: float | int | str | None) -> str:
    """Format one standard LS-DYNA 10-column field."""
    if value is None or value == "":
        return " " * 10
    if isinstance(value, str):
        if len(value) > 10:
            raise ValueError(f"String '{value}' exceeds one 10-column keyword field.")
        return f"{value:>10s}"
    if isinstance(value, int):
        return f"{value:10d}"

    # Use compact general format and fail explicitly if it cannot fit.
    value_text = f"{value:.6g}"
    if len(value_text) > 10:
        value_text = f"{value:.3e}"
    if len(value_text) > 10:
        raise ValueError(f"Numeric value {value} cannot fit in a 10-column field.")
    return f"{value_text:>10s}"


def kw_card(*values: float | int | str | None) -> str:
    """Create exactly one 80-column LS-DYNA data card."""
    if len(values) > 8:
        raise ValueError("A standard LS-DYNA card cannot exceed eight fields.")
    padded = list(values) + [None] * (8 - len(values))
    line = "".join(kw_field(v) for v in padded)
    if len(line) != 80:
        raise RuntimeError(f"Generated card is {len(line)} columns, expected 80.")
    return line


def sale_structured_mesh_card(
    mshid: int,
    dpid: int,
    nbid: int,
    ebid: int,
    tdeath: float,
) -> str:
    # R14 Card 1: MSHID, DPID, NBID, EBID, blank, blank, blank, TDEATH.
    return kw_card(mshid, dpid, nbid, ebid, None, None, None, tdeath)


def sale_ammg_card(name: str, mid: int, eosid: int, pref: float = 0.0) -> str:
    # R14 Card 1: AMMGNM, MID, EOSID, blank x4, PREF.
    return kw_card(name, mid, eosid, None, None, None, None, pref)


def sale_fill_card1(
    mshid: int,
    ammg_name: str,
    nsample: int = 3,
    vid: int | None = None,
) -> str:
    # R14 Card 1:
    # field 1 MSHID, field 2 blank, field 3 AMMGTO,
    # field 4 blank, field 5 NSAMPLE, fields 6-7 blank, field 8 VID.
    return kw_card(
        mshid, None, ammg_name, None, nsample, None, None,
        None if vid in (None, 0) else vid,
    )


def sale_fill_card2(
    geom: str,
    inout: int = 0,
    e1: float | int | None = None,
    e2: float | int | None = None,
    e3: float | int | None = None,
    e4: float | int | None = None,
    e5: float | int | None = None,
) -> str:
    # R14 Card 2: GEOM, IN/OUT, E1, E2, E3, E4, E5, blank.
    return kw_card(geom, inout, e1, e2, e3, e4, e5, None)


def sale_boundary_face_card(
    bctype: str,
    mshid: int,
    negx: int,
    posx: int,
    negy: int,
    posy: int,
    negz: int = 0,
    posz: int = 0,
) -> str:
    return kw_card(bctype, mshid, negx, posx, negy, posy, negz, posz)

def control_points_uniform(cpid: int, segments: Iterable[tuple[float, float]]) -> list[str]:
    """
    Create an ICASE=0 control-point card.

    segments = [(end_coordinate, requested_dx), ...]
    Node indices are generated so that the number of elements in each
    segment is an integer. The actual spacing is printed in deck comments.
    """
    segments = list(segments)
    if not segments:
        raise ValueError("At least one segment is required.")

    lines = [
        "*ALE_STRUCTURED_MESH_CONTROL_POINTS",
        csv(cpid, 0, 1.0, 0.0),
    ]

    start_x = segments[0][0]
    # The first tuple is interpreted as (start_coordinate, 0.0).
    if abs(segments[0][1]) > 1e-15:
        raise ValueError("First control-point tuple must be (start_coordinate, 0.0).")

    node_index = 1
    lines.append(csv(node_index, start_x, 0.0))
    previous = start_x

    for end_x, requested_dx in segments[1:]:
        length = end_x - previous
        if length <= 0.0:
            raise ValueError("Control-point coordinates must be strictly increasing.")
        if requested_dx <= 0.0:
            raise ValueError("Requested spacing must be positive.")
        ne = max(1, round(length / requested_dx))
        node_index += ne
        actual_dx = length / ne
        lines.append(
            f"$ segment {previous:g} -> {end_x:g}: "
            f"{ne} elements, actual dx={actual_dx:.6g}"
        )
        lines.append(csv(node_index, end_x, 0.0))
        previous = end_x

    return lines


def mat_johnson_cook(
    mid: int,
    rho: float,
    shear: float,
    a: float,
    b: float,
    n: float,
    c: float,
    m: float,
    tm: float,
    tr: float,
    eps0: float,
    cp: float,
) -> list[str]:
    """
    Johnson-Cook plasticity without an erosion law.
    Pressure response is supplied independently by *EOS_GRUNEISEN.
    """
    return [
        "*MAT_JOHNSON_COOK",
        "$ MID,RO,G,E,PR,DTF,VP,RATEOP",
        csv(mid, rho, shear, 0.0, 0.0, 0.0, 0.0, 0.0),
        "$ A,B,N,C,M,TM,TR,EPS0",
        csv(a, b, n, c, m, tm, tr, eps0),
        "$ CP,PC,SPALL,IT,D1,D2,D3,D4",
        "$ D1=100 suppresses uncalibrated JC failure in this concept model.",
        csv(cp, -1.0e20, 0.0, 0, 100.0, 0.0, 0.0, 0.0),
        "$ D5,EROD,EFMIN,NUMINT",
        "$ EROD=1 disables element erosion; penetration is S-ALE advection.",
        csv(0.0, 1.0, 1.0e-6, 0),
    ]


def eos_gruneisen(
    eosid: int,
    c0: float,
    s1: float,
    gamma0: float,
    a: float,
) -> list[str]:
    return [
        "*EOS_GRUNEISEN",
        "$ EOSID,C,S1,S2,S3,GAMMA0,A,E0",
        csv(eosid, c0, s1, 0.0, 0.0, gamma0, a, 0.0),
        "$ V0,unused,LCID",
        csv(1.0, 0, 0),
    ]


def build_deck(case: Case) -> str:
    l1_end = case.layer_1_t
    l2_end = l1_end + case.layer_2_t
    l3_end = l2_end + case.layer_3_t

    lines: list[str] = [
        "*KEYWORD",
        "*TITLE",
        "S-ALE AXISYMMETRIC IMPEDANCE-GRADED IMPACT",
        "$",
        "$ Units: mm - ms - g - N - MPa",
        "$ X = radial coordinate; Y = impact/axis coordinate.",
        "$ Generic concept case; non-eroding baseline for robust first execution.",
        "$",
        "*CONTROL_TERMINATION",
        csv(case.end_time, 0, 0.0, 0.0, 0.0, 0),
        "*CONTROL_TIMESTEP",
        csv(0.0, 0.67, 0, 0.0, 0.0, 0, 0, 0),
        "*CONTROL_ENERGY",
        csv(2, 2, 2, 2),
        "*DATABASE_BINARY_D3PLOT",
        csv(case.d3plot_dt),
        "*DATABASE_GLSTAT",
        csv(case.d3plot_dt),
        "*DATABASE_MATSUM",
        csv(case.d3plot_dt),
        "$",
        "$ Two nodes are sufficient: S-ALE generates its own mesh.",
        "$ NID=1 is the mesh origin/reference node.",
        "$ NID=2 is the projectile ellipsoid center.",
        "*NODE",
        csv(1, 0.0, 0.0, 0.0),
        csv(2, 0.0, case.projectile_center_y, 0.0),
        "$",
        "$ Structured axisymmetric mesh: fine impact corridor plus outer padding.",
        "*ALE_STRUCTURED_MESH",
        "$ MSHID,DPID,NBID,EBID,TDEATH",
        sale_structured_mesh_card(1, 900, 1000000, 1000000, 1.0e16),
        "$ CPIDX,CPIDY,CPIDZ,NID0,LCSID",
        csv(1001, 1002, 0, 1, 0),
    ]

    lines += control_points_uniform(
        1001,
        [
            (0.0, 0.0),
            (12.0, case.radial_dx),
            (15.0, 0.50),
        ],
    )

    lines += control_points_uniform(
        1002,
        [
            (-24.0, 0.0),
            (-18.0, 0.50),
            (18.0, case.axial_dx),
            (40.0, 0.50),
        ],
    )

    lines += [
        "$",
        "$ AMMG definitions. AXISYM corresponds to 2D axisymmetric S-ALE.",
        "*ALE_STRUCTURED_MULTI-MATERIAL_GROUP_AXISYM",
        sale_ammg_card("AIR", 1, 1, 0.0),
        "*ALE_STRUCTURED_MULTI-MATERIAL_GROUP_AXISYM",
        sale_ammg_card("PROJ", 2, 2, 0.0),
        "*ALE_STRUCTURED_MULTI-MATERIAL_GROUP_AXISYM",
        sale_ammg_card("AL_FRONT", 3, 3, 0.0),
        "*ALE_STRUCTURED_MULTI-MATERIAL_GROUP_AXISYM",
        sale_ammg_card("CU_LAYER", 4, 4, 0.0),
        "*ALE_STRUCTURED_MULTI-MATERIAL_GROUP_AXISYM",
        sale_ammg_card("ST_BACK", 5, 5, 0.0),
        "*ALE_STRUCTURED_MULTI-MATERIAL_GROUP_AXISYM",
        sale_ammg_card("VACUUM", 6, 0, 0.0),
        "$",
        "$ Background air.",
        "*MAT_NULL",
        csv(1, 1.225e-6, -1.0e-6, 0.0, 0.0, 0.0, 0.0, 0.0),
        "*EOS_LINEAR_POLYNOMIAL",
        "$ EOSID,C0,C1,C2,C3,C4,C5,C6",
        csv(1, 0.0, 0.142, 0.0, 0.0, 0.0, 0.0, 0.0),
        "$ E0,V0",
        csv(0.0, 1.0),
        "$",
        "$ Vacuum AMMG. This is not initially filled; it is retained as",
        "$ an ALE failure-switch fallback required by R14 when erosion exists.",
        "*MAT_VACUUM",
        csv(6, 1.0e-12),
        "$",
        "$ Generic high-strength steel penetrator.",
    ]

    lines += mat_johnson_cook(
        2, 7.85e-3, 79_300.0,
        1000.0, 600.0, 0.26, 0.014, 1.03,
        1793.0, 293.0, 0.001, 477.0,
    )
    lines += eos_gruneisen(2, 4570.0, 1.49, 1.93, 0.50)

    lines += [
        "$",
        "$ Generic aluminum-like front layer.",
    ]
    lines += mat_johnson_cook(
        3, 2.70e-3, 26_000.0,
        350.0, 400.0, 0.34, 0.015, 1.00,
        925.0, 293.0, 0.001, 900.0,
    )
    lines += eos_gruneisen(3, 5328.0, 1.338, 2.00, 0.48)

    lines += [
        "$",
        "$ Generic copper-like momentum-spreading interlayer.",
    ]
    lines += mat_johnson_cook(
        4, 8.93e-3, 45_000.0,
        90.0, 292.0, 0.31, 0.025, 1.09,
        1356.0, 293.0, 0.001, 385.0,
    )
    lines += eos_gruneisen(4, 3940.0, 1.489, 2.02, 0.47)

    lines += [
        "$",
        "$ Generic medium-strength steel backing.",
    ]
    lines += mat_johnson_cook(
        5, 7.85e-3, 79_300.0,
        600.0, 500.0, 0.26, 0.014, 1.03,
        1793.0, 293.0, 0.001, 477.0,
    )
    lines += eos_gruneisen(5, 4570.0, 1.49, 1.93, 0.50)

    lines += [
        "$",
        "$ Target geometry is parameterized through boxes.",
        "*DEFINE_BOX",
        csv(101, 0.0, case.target_radius, 0.0, l1_end, -1.0, 1.0),
        "*DEFINE_BOX",
        csv(102, 0.0, case.target_radius, l1_end, l2_end, -1.0, 1.0),
        "*DEFINE_BOX",
        csv(103, 0.0, case.target_radius, l2_end, l3_end, -1.0, 1.0),
        "$",
        "$ Initial velocity for the projectile material.",
        "*DEFINE_VECTOR",
        csv(201, 0.0, case.velocity, 0.0),
        "$",
        "$ Volume filling is executed in order: background, layers, projectile.",
        "*ALE_STRUCTURED_MESH_VOLUME_FILLING",
        "$    mshid              ammgto             nsample                           vid",
        sale_fill_card1(1, "AIR", 3),
        "$     geom    in/out        e1        e2        e3        e4        e5",
        sale_fill_card2("ALL"),
        "*ALE_STRUCTURED_MESH_VOLUME_FILLING",
        "$    mshid              ammgto             nsample                           vid",
        sale_fill_card1(1, "AL_FRONT", 3),
        "$     geom    in/out        e1        e2        e3        e4        e5",
        sale_fill_card2("BOXCOR", 0, 101),
        "*ALE_STRUCTURED_MESH_VOLUME_FILLING",
        "$    mshid              ammgto             nsample                           vid",
        sale_fill_card1(1, "CU_LAYER", 3),
        "$     geom    in/out        e1        e2        e3        e4        e5",
        sale_fill_card2("BOXCOR", 0, 102),
        "*ALE_STRUCTURED_MESH_VOLUME_FILLING",
        "$    mshid              ammgto             nsample                           vid",
        sale_fill_card1(1, "ST_BACK", 3),
        "$     geom    in/out        e1        e2        e3        e4        e5",
        sale_fill_card2("BOXCOR", 0, 103),
        "*ALE_STRUCTURED_MESH_VOLUME_FILLING",
        "$    mshid              ammgto             nsample                           vid",
        sale_fill_card1(1, "PROJ", 5, 201),
        "$     geom    in/out      node        rx        ry        rz     lcsid",
        sale_fill_card2(
            "ELLIPSOID",
            0,
            2,
            case.projectile_radius,
            case.projectile_half_length,
            case.projectile_radius,
            0,
        ),
        "$",
        "$ Axis face: no-flow/symmetry. Remaining outer faces: non-reflecting.",
        "*BOUNDARY_SALE_MESH_FACE",
        sale_boundary_face_card("NOFLOW", 1, 1, 0, 0, 0, 0, 0),
        sale_boundary_face_card("NONREFL", 1, 0, 1, 1, 1, 0, 0),
        "$",
        "*END",
    ]

    return "\n".join(lines) + "\n"


def validate_text(deck: str) -> None:
    required = [
        "*ALE_STRUCTURED_MESH",
        "*ALE_STRUCTURED_MULTI-MATERIAL_GROUP_AXISYM",
        "*ALE_STRUCTURED_MESH_VOLUME_FILLING",
        "*BOUNDARY_SALE_MESH_FACE",
        "*MAT_JOHNSON_COOK",
        "*EOS_GRUNEISEN",
        "*END",
    ]
    missing = [k for k in required if k not in deck]
    if missing:
        raise RuntimeError(f"Missing required keywords: {missing}")

    if deck.count("*ALE_STRUCTURED_MESH_VOLUME_FILLING") != 5:
        raise RuntimeError("Unexpected number of volume-filling blocks.")

    deck_lines = deck.splitlines()

    def next_data_line(keyword_index: int) -> str:
        j = keyword_index + 1
        while j < len(deck_lines) and (
            not deck_lines[j].strip() or deck_lines[j].lstrip().startswith("$")
        ):
            j += 1
        if j >= len(deck_lines):
            raise RuntimeError("Keyword has no following data card.")
        return deck_lines[j]

    # *ALE_STRUCTURED_MESH Card 1:
    # TDEATH must be in field 8, not field 5.
    mesh_i = deck_lines.index("*ALE_STRUCTURED_MESH")
    mesh_card = next_data_line(mesh_i)
    if len(mesh_card) != 80:
        raise RuntimeError("*ALE_STRUCTURED_MESH Card 1 is not 80 columns.")
    if mesh_card[40:70].strip():
        raise RuntimeError(
            "*ALE_STRUCTURED_MESH fields 5-7 must be blank before TDEATH."
        )
    if not mesh_card[70:80].strip():
        raise RuntimeError("*ALE_STRUCTURED_MESH TDEATH field is blank.")

    # AMMG Card 1:
    # field 1 name, field 2 MID, field 3 EOSID, field 8 PREF.
    ammg_indices = [
        i for i, line in enumerate(deck_lines)
        if line.strip() == "*ALE_STRUCTURED_MULTI-MATERIAL_GROUP_AXISYM"
    ]
    if len(ammg_indices) != 6:
        raise RuntimeError(f"Expected 6 AMMG definitions, found {len(ammg_indices)}.")
    for i in ammg_indices:
        card = next_data_line(i)
        if len(card) != 80:
            raise RuntimeError("AMMG Card 1 is not 80 columns.")
        if not card[0:10].strip() or not card[10:20].strip() or not card[20:30].strip():
            raise RuntimeError("AMMG name/MID/EOSID field placement is invalid.")
        if card[30:70].strip():
            raise RuntimeError("AMMG fields 4-7 must be blank.")

    # Volume-filling Card 1:
    # MSHID field 1, AMMGTO field 3, NSAMPLE field 5, VID field 8.
    fill_indices = [
        i for i, line in enumerate(deck_lines)
        if line.strip() == "*ALE_STRUCTURED_MESH_VOLUME_FILLING"
    ]
    for i in fill_indices:
        card1 = next_data_line(i)
        if len(card1) != 80:
            raise RuntimeError("Volume-filling Card 1 is not 80 columns.")
        if not card1[0:10].strip():
            raise RuntimeError("MSHID must be in field 1.")
        if card1[10:20].strip():
            raise RuntimeError("Volume-filling field 2 must be blank.")
        if not card1[20:30].strip():
            raise RuntimeError("AMMGTO must be in field 3.")
        if card1[30:40].strip():
            raise RuntimeError("Volume-filling field 4 must be blank.")
        if not card1[40:50].strip():
            raise RuntimeError("NSAMPLE must be in field 5.")
        if card1[50:70].strip():
            raise RuntimeError("Volume-filling fields 6-7 must be blank.")

    # R14 erosion/vacuum consistency check.
    if "*MAT_VACUUM" not in deck or "VACUUM" not in deck:
        raise RuntimeError("Vacuum material/AMMG fallback is missing.")

    # Every MAT_015 Card 4a in this generator must use EROD != 0.
    for i, line in enumerate(deck_lines):
        if line.strip() != "*MAT_JOHNSON_COOK":
            continue
        data_cards = []
        j = i + 1
        while j < len(deck_lines) and len(data_cards) < 4:
            candidate = deck_lines[j]
            if candidate.startswith("*"):
                break
            if candidate.strip() and not candidate.lstrip().startswith("$"):
                data_cards.append(candidate)
            j += 1
        if len(data_cards) != 4:
            raise RuntimeError("MAT_JOHNSON_COOK does not contain four data cards.")
        card4 = [v.strip() for v in data_cards[3].split(",")]
        if len(card4) < 2 or float(card4[1]) == 0.0:
            raise RuntimeError("MAT_JOHNSON_COOK EROD must be nonzero in V4.")

    if deck.strip().splitlines()[-1] != "*END":
        raise RuntimeError("Deck does not terminate with *END.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate the S-ALE axisymmetric layered-impact LS-DYNA deck."
    )
    parser.add_argument("--velocity", type=float, default=1200.0,
                        help="Projectile velocity in m/s (= mm/ms).")
    parser.add_argument("--dx", type=float, default=0.25,
                        help="Fine radial/axial mesh size in mm.")
    parser.add_argument("--end-time", type=float, default=0.040,
                        help="Termination time in ms.")
    parser.add_argument("-o", "--output",
                        default="sale_axisym_layered_penetration.k",
                        help="Output keyword filename.")
    args = parser.parse_args()

    if args.velocity <= 0.0:
        parser.error("--velocity must be positive.")
    if not 0.10 <= args.dx <= 1.00:
        parser.error("--dx should be between 0.10 and 1.00 mm for this demonstrator.")
    if args.end_time <= 0.0:
        parser.error("--end-time must be positive.")

    case = Case(
        velocity=args.velocity,
        radial_dx=args.dx,
        axial_dx=args.dx,
        end_time=args.end_time,
    )

    deck = build_deck(case)
    validate_text(deck)

    path = Path(args.output)
    path.write_text(deck, encoding="ascii")
    print(f"Generated: {path.resolve()}")
    print(f"Velocity : {case.velocity:g} m/s")
    print(f"Fine mesh: {case.radial_dx:g} mm")
    print(f"End time : {case.end_time:g} ms")
    print("Note: text-level checks passed; run d3hsp/messag checks in LS-DYNA.")


if __name__ == "__main__":
    main()
