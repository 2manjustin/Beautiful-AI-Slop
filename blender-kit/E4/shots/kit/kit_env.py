"""kit_env.py - test bench for props_kit / act_kit: plain wood stage in the F1-F3 light. start(res) ... save(name); then  bash r.sh name [spp] [res]"""
import os, sys, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "skill", "scripts")]
import bpy
import numpy as np
from mathutils import Vector
import brick_engine as E, figure_sculpt as FS, figure_e as FE, room as R, props_a as PA
rad = math.radians


def start(res=(960, 540)):
    cam, tgt = E.reset_scene(res, engine="CYCLES", samples=32); FS.reset(); sc = bpy.context.scene; sc.view_settings.view_transform = "Khronos PBR Neutral"; cy = sc.cycles
    cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 8; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.denoiser = "OPENIMAGEDENOISE"; cy.sample_clamp_indirect = 4
    w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (.62, .42, .28, 1); w.inputs[1].default_value = .42; return cam, tgt


def floor(z=0, col=None):
    FS.block("stage", (60, 60, .2), (0, 0, z - .1), R.wood("table_brown", "#AE7852", "#BA845D", .38, .2, "X", .7) if not col else FS.pmat("stage" + col, col, .8, 0), None, 0)


def aim(cam, tgt, loc, at, lens=50, fstop=None):
    cam.location = loc; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; cam.data.dof.use_dof = bool(fstop)
    if fstop: cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = fstop
    R.light_rig(Vector(loc), Vector(at), fill=600)


def save(name):
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "blend", name + ".blend"), compress=False); print("saved", name, flush=True)
