# Recovered V4 mechanical design archive

This directory preserves the earlier AI-assisted V4 design package for Felipe's mechanical prototype, including individual STEP solids, printable STL meshes, printable fastener models, assembly reference STEP, design generator and the original design notes. The physical assembly photographs elsewhere in this repository document the project, but do not establish that every V4 component was manufactured or tested.

![Archived CAD assembly rendering](assembly_preview.png)

- [Start here](START_HERE.md) and [assembly instructions](ASSEMBLY.md)
- [Print list](PRINT_LIST.md) and [fastener map](FASTENER_MAP.md)
- [Archived design checks](DESIGN_CHECKS.md) and [verification record](verification.json)
- [STEP solids](STEP/) · [STL printable parts](STL/) · [STL fasteners](FASTENERS/)
- [CAD generator](build_arm.py) (CadQuery 2.7; additional NumPy/matplotlib dependencies for rendering)

The original design checks are **historical archive contents**, not independently reproduced in the present software release. V3 interface fit was recorded as physically tested; the full V4 assembly was not verified. No payload rating, engineering certification or hardware safety claim is made. Check dimensions, clearances, materials and power requirements before use.

The verified new Python workbench is a reduced mathematical model; it does not load, validate or simulate contact between these CAD files.

The contributed CAD model files and design illustrations are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), except any separately identified third-party material. Original generator source is MIT, consistent with the repository license. Manufacturer names identify compatibility, not endorsement.
