# Shed Expanded

<p align="center">
  <img src="https://img.shields.io/badge/BentleyPlayz-Creator-8B5CF6?style=for-the-badge" alt="BentleyPlayz Creator" />
  <img src="https://img.shields.io/badge/Stardew%20Valley-1.6-2EA44F?style=for-the-badge" alt="Stardew Valley 1.6" />
  <img src="https://img.shields.io/badge/SMAPI-4.x-2563EB?style=for-the-badge" alt="SMAPI 4.x" />
  <img src="https://img.shields.io/github/actions/workflow/status/bentleyplayz59-creator/Shed-Expanded/build.yml?branch=main&style=for-the-badge&label=build" alt="Build status" />
</p>

<p align="center">
  <a href="https://nightly.link/bentleyplayz59-creator/Shed-Expanded/workflows/build/main/ShedExpanded-Mod.zip"><img src="https://img.shields.io/badge/DOWNLOAD-Latest%20Build-16A34A?style=for-the-badge&logo=githubactions" alt="Download latest successful build artifact" /></a>
  <a href="https://github.com/bentleyplayz59-creator/Shed-Expanded/releases"><img src="https://img.shields.io/badge/DOWNLOAD-GitHub%20Releases-7C3AED?style=for-the-badge&logo=github" alt="Download releases" /></a>
  &nbsp; <a href="https://discord.gg/g88sJZpdq9">Discord Support</a>
</p>

Shed Expanded adds a two-tier shed upgrade progression to Stardew Valley, with larger custom interiors and paintable exterior designs.

## Features
- Two buildable shed tiers: **Shed Expanded** and **Shed Expanded Plus**.
- Custom expanded interiors for both tiers.
- Custom exterior textures with separate wall, roof, and trim paint-mask groups.
- Generated maps, textures, and building data are validated during CI.
- Installable SMAPI mod packaged as a single correctly rooted folder.

## Current version
- Mod version: `0.2.3`
- Mod ID: `BentleyPlayz.ShedExpanded`
- Game: Stardew Valley 1.6+
- Mod loader: SMAPI 4.0.0+

## Download and install
1. Open the [GitHub Releases page](https://github.com/bentleyplayz59-creator/Shed-Expanded/releases).
2. Download the latest `ShedExpanded` ZIP.
3. Extract it. The archive contains one top-level `ShedExpanded/` folder.
4. Copy that complete folder into the game's `Mods/` directory.
5. Launch Stardew Valley through SMAPI.

Expected structure:

```text
Stardew Valley/
└── Mods/
    └── ShedExpanded/
        ├── manifest.json
        ├── BentleyPlayz.ShedExpanded.dll
        └── content/
```

## Build and validation
GitHub Actions generates both exterior tiers and their paint masks, builds the expanded interior maps, validates the generated assets, compiles the SMAPI mod, and checks that the release ZIP contains exactly one top-level `ShedExpanded/` folder.

The workflow also uploads visual QA previews as a separate Actions artifact.

## Support
For installation help or bug reports, join the [BentleyPlayz Discord Support Server](https://discord.gg/g88sJZpdq9). Include your game version, SMAPI version, and SMAPI log.
