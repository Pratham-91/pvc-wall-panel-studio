# PVC Wall Panel Studio — 3D PBR Room Planner

Interactive 3D PBR interior simulator for designing PVC wall panel layouts, custom repeating patterns, and material estimates.

## Live Website
https://pratham-91.github.io/pvc-wall-panel-studio/

## Features
- **3D PBR Rendering**: Three.js MeshStandardMaterial with dynamic normal, roughness, and metalness maps, ACES Filmic tone mapping, soft shadows, and PMREM studio environment reflections.
- **Catalog & Custom Uploads**: Includes 10 built-in PVC sheet designs (including the combined 8007 Gold Fluted & Stone sheet) plus custom sheet photo uploads with surface relief profiles.
- **Natural Lighting Simulator**: Adjust Sun Time (06:00–20:30), Sun Angle, Brightness, Ceiling Lights, and 3D Relief, or pick presets (Morning Daylight, Natural Noon, Golden Hour, Warm Evening, Gallery Spot).
- **Paintable Walls, Pillar & Niches**: Paint individual strips/blocks on every wall, niche return, and all three pillar faces in 3D or on the 2D elevation.
- **Pattern Recommender & Builder**: One-click whole-room or single-wall pattern recommendations plus custom vertical, horizontal, checkerboard, and dado pattern builders.
- **Blender Asset Pipeline**: Includes scripts/pvc_panel_blender_pbr.py for generating 3D fluted PVC wall panels and exporting .glb assets with Principled BSDF materials.
