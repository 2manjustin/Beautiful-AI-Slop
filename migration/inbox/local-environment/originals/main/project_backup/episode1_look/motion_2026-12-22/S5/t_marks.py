import studio_build as B, bpy
K=B.kits(); B.reset(); S=K.set_kit.restaurant(); bpy.context.view_layer.update()
for n in S["marks"]:
    if any(q in n for q in ("hero","pennant","door","counter","aisle_s","n1","free","window_p","window_1")): m=S["marks"][n]; print(n,[round(v,2) for v in m["pos"]],m["rot"],m["seated"])
print({k:(tuple(round(q,2) for q in v["pos"]),v["size"],v["rot"]) for k,v in S["tables"].items()})
for k,v in B.things_of(S).items(): print(k,[round(q,2) for q in v.matrix_world.translation])
