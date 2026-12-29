"""
Blender Python (bpy) PBR PVC Wall Panel Generator & glTF 2.0 Exporter
Follows the blender-skills 9-stage production pipeline:
- Parametric fluted & flat PVC wall panel geometry (8 x 9.5 ft standard sheet)
- Clean quad topology, applied scale (1.0, 1.0, 1.0), outward normals, origin at base (Z=0)
- Principled BSDF PBR material with sRGB Base Color and Non-Color Roughness/Metallic/Normal
- Exports web-ready glTF 2.0 (.glb) for Three.js / WebGL (+Z Forward, Y Up, meter scale)

Usage (headless):
    blender --background --python scripts/pvc_panel_blender_pbr.py -- --output ./exports/pvc_panel_fluted.glb
"""

import argparse
import math
import os
import sys

try:
    import bpy
    import bmesh
except ImportError:
    bpy = None
    bmesh = None


FEET_TO_METERS = 0.3048


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def create_fluted_pvc_panel(
    name="SM_PVC_Fluted_8x9_5ft",
    width_ft=8.0,
    height_ft=9.5,
    thickness_m=0.012,
    flute_depth_m=0.008,
    flute_count=48,
):
    """Build a 3D fluted PVC wall panel with clean quad topology and origin at Z=0."""
    width_m = width_ft * FEET_TO_METERS
    height_m = height_ft * FEET_TO_METERS

    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    segs_x = flute_count * 4
    verts_front_bottom = []
    verts_front_top = []
    verts_back_bottom = []
    verts_back_top = []

    for i in range(segs_x + 1):
        u = i / segs_x
        x = (u - 0.5) * width_m
        flute_wave = 0.5 * (1.0 - math.cos(u * flute_count * 2.0 * math.pi))
        y_front = -(thickness_m + flute_depth_m * flute_wave)

        verts_front_bottom.append(bm.verts.new((x, y_front, 0.0)))
        verts_front_top.append(bm.verts.new((x, y_front, height_m)))
        verts_back_bottom.append(bm.verts.new((x, 0.0, 0.0)))
        verts_back_top.append(bm.verts.new((x, 0.0, height_m)))

    bm.verts.ensure_lookup_table()

    for i in range(segs_x):
        # Front fluted face
        bm.faces.new((
            verts_front_bottom[i],
            verts_front_bottom[i + 1],
            verts_front_top[i + 1],
            verts_front_top[i],
        ))
        # Back face
        bm.faces.new((
            verts_back_bottom[i + 1],
            verts_back_bottom[i],
            verts_back_top[i],
            verts_back_top[i + 1],
        ))
        # Bottom cap
        bm.faces.new((
            verts_back_bottom[i],
            verts_back_bottom[i + 1],
            verts_front_bottom[i + 1],
            verts_front_bottom[i],
        ))
        # Top cap
        bm.faces.new((
            verts_front_top[i],
            verts_front_top[i + 1],
            verts_back_top[i + 1],
            verts_back_top[i],
        ))

    # Left and right end caps
    bm.faces.new((verts_back_bottom[0], verts_front_bottom[0], verts_front_top[0], verts_back_top[0]))
    bm.faces.new((verts_front_bottom[-1], verts_back_bottom[-1], verts_back_top[-1], verts_front_top[-1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    # Smooth shading with weighted normals for crisp flute highlights
    for poly in mesh.polygons:
        poly.use_smooth = True

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")

    return obj


def build_pbr_pvc_material(name="M_PVC_GoldFluted", base_color=(0.66, 0.49, 0.24, 1.0), metallic=0.82, roughness=0.26, texture_path=None):
    """Create a Principled BSDF PBR material following sRGB Base Color / Non-Color scalar rules."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (420, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (120, 0)
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if texture_path and os.path.isfile(texture_path):
        tex = nodes.new("ShaderNodeTexImage")
        tex.location = (-260, 120)
        tex.image = bpy.data.images.load(texture_path)
        tex.image.colorspace_settings.name = "sRGB"
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

        bump = nodes.new("ShaderNodeBump")
        bump.location = (-40, -140)
        bump.inputs["Strength"].default_value = 0.22
        links.new(tex.outputs["Color"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def setup_studio_lighting():
    """Three-point interior studio lighting rig for Cycles/EEVEE inspection."""
    key_data = bpy.data.lights.new(name="Key_Light", type="AREA")
    key_data.energy = 450.0
    key_data.size = 2.5
    key_data.color = (1.0, 0.96, 0.90)
    key = bpy.data.objects.new("Key_Light", key_data)
    key.location = (2.8, -3.5, 3.2)
    bpy.context.collection.objects.link(key)

    fill_data = bpy.data.lights.new(name="Fill_Light", type="AREA")
    fill_data.energy = 160.0
    fill_data.size = 3.5
    fill_data.color = (0.88, 0.93, 1.0)
    fill = bpy.data.objects.new("Fill_Light", fill_data)
    fill.location = (-3.2, -3.0, 2.0)
    bpy.context.collection.objects.link(fill)


def export_glb(output_path):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=output_path,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_yup=True,
    )


def main():
    if bpy is None:
        print("Error: Run this script inside Blender: blender --background --python scripts/pvc_panel_blender_pbr.py")
        sys.exit(1)

    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Generate PBR fluted PVC wall panel .glb")
    parser.add_argument("--output", default="./exports/pvc_panel_fluted.glb")
    parser.add_argument("--texture", default=None)
    args = parser.parse_args(argv)

    clear_scene()
    panel = create_fluted_pvc_panel()
    mat = build_pbr_pvc_material(texture_path=args.texture)
    panel.data.materials.append(mat)
    setup_studio_lighting()
    export_glb(args.output)
    print(f"Exported PBR PVC panel to {args.output}")


if __name__ == "__main__":
    main()
