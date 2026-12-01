# Attribution & Licensing Boundaries

`figsmith` is released under the **MIT License** for all original code, schemas,
installers, workflow instructions (`SKILL.md`, `workflows/*.md`), style guides
(`style-guides/*.md`), and original visual decomposition cards (`specs/*.md`)
authored in this repository.

## Copyright Boundary for External Research Figures & Assets

To keep this repository lightweight and legally compliant, **no third-party
published paper figures or copyrighted vector extractions are redistributed in
this Git repository**.

When users optionally fetch external reference materials into their local cache
(`~/.cache/figsmith/`) or interoperate with companion projects, the following
upstream licenses and ownership boundaries apply:

1. **CVF Open Access (`openaccess.thecvf.com`)**
   - Copyright of CVPR / ICCV / WACV papers and figures is retained by the
     original authors and/or publishing societies (e.g., IEEE).
   - Metadata indices and abstract text-only style specs in `figsmith` are
     original analytical descriptions. Any locally cached paper figures are for
     personal academic reference only.

2. **PaperBanana & PaperBananaBench (`llmsresearch/paperbanana`)**
   - Framework code is licensed under Apache-2.0.
   - `figsmith` independently implements a zero-API-key, subscription-native
     Agent Skill workflow inspired by structured academic illustration pipelines
     (Retrieve -> Plan -> Stylize -> Render -> Visual Critic).
   - Benchmark figures from NeurIPS/ICML remain copyright of their original
     authors and are not redistributed here.

3. **Research Figure Library / 研图 (`RuntimeWarning/research-figure-library`)**
   - Repository tooling/catalog scripts are documented under MIT; third-party
     paper figures and extracted elements retain their original authors'
     copyright and are for academic research/reference only.
   - Third-party open icon packs cataloged upstream follow their respective
     upstream licenses.

4. **Paper Figure to Figma (`sidiangongyuan/paper-figure-to-figma`)**
   - Licensed under MIT for code.
   - `figsmith` adopts a loose-coupling interoperability strategy and aligns its
     `Scene IR v1` schema (`schemas/scene.v1.schema.json`) so scenes authored by
     `figsmith` can be handed off directly to `paper-figure-to-figma` + official
     `figma-use` when the user has Figma MCP connected.
