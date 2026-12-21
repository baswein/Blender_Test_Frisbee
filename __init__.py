import math
import bpy
import bmesh
from bpy_extras.object_utils import AddObjectHelper, object_data_add


class MESH_OT_primitive_frisbee_add(bpy.types.Operator, AddObjectHelper):
    """Add a Frisbee mesh object to the scene"""
    bl_idname = "mesh.primitive_frisbee_add"
    bl_label = "Frisbee"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        bm = bmesh.new()

        # Simple frisbee profile revolved around Z: (radius, z)
        segments = 32
        profile = [
            (0.0, 0.08),
            (0.75, 0.07),
            (0.95, 0.03),
            (1.0, 0.0),
            (0.98, -0.10),
            (0.90, -0.10),
            (0.88, 0.01),
            (0.68, 0.04),
            (0.0, 0.05),
        ]

        rings = []
        for r, z in profile:
            if r == 0.0:
                rings.append([bm.verts.new((0.0, 0.0, z))])
            else:
                ring = [
                    bm.verts.new((
                        r * math.cos(2.0 * math.pi * i / segments),
                        r * math.sin(2.0 * math.pi * i / segments),
                        z,
                    ))
                    for i in range(segments)
                ]
                rings.append(ring)

        for ring_a, ring_b in zip(rings, rings[1:]):
            if len(ring_a) == 1:
                center = ring_a[0]
                for i in range(segments):
                    bm.faces.new((center, ring_b[i], ring_b[(i + 1) % segments]))
            elif len(ring_b) == 1:
                center = ring_b[0]
                for i in range(segments):
                    bm.faces.new((ring_a[i], center, ring_a[(i + 1) % segments]))
            else:
                for i in range(segments):
                    j = (i + 1) % segments
                    bm.faces.new((ring_a[i], ring_b[i], ring_b[j], ring_a[j]))

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

        mesh = bpy.data.meshes.new("Frisbee")
        bm.to_mesh(mesh)
        bm.free()

        object_data_add(context, mesh, operator=self)
        return {"FINISHED"}


def menu_func(self, _context):
    self.layout.operator(MESH_OT_primitive_frisbee_add.bl_idname, icon="MESH_CYLINDER")


def register():
    bpy.utils.register_class(MESH_OT_primitive_frisbee_add)
    bpy.types.VIEW3D_MT_mesh_add.append(menu_func)


def unregister():
    bpy.types.VIEW3D_MT_mesh_add.remove(menu_func)
    bpy.utils.unregister_class(MESH_OT_primitive_frisbee_add)
