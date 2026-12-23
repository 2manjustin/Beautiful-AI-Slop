from ed import sub
sub("skill/scripts/hair_locks.py",[('F.append((a, b, b + ring, a + ring))','F.append((a, a + ring, b + ring, b))'),
 ('F.append(tuple(base + j for j in range(ring))[::-1]); F.append(tuple(base + seg * ring + j for j in range(ring)))','F.append(tuple(base + j for j in range(ring))); F.append(tuple(base + seg * ring + j for j in range(ring))[::-1])'),
 ('{"GRANDMA": 5, "GRANDPA": 3}.get(n, 2)','{"GRANDMA": 3, "GRANDPA": 3}.get(n, 2)')])
sub("skill/scripts/room.py",[('hexc("#FFA04A")','hexc("#FF9038")'),('hexc("#FF5426")','hexc("#F03414")'),('hexc("#C81E0C")','hexc("#B01208")'),('"#B3201A", 0.42, 0.15','"#961C17", 0.48, 0.08'),('dark="#9A1712"','dark="#7E1511"'),('.default_value = .32','.default_value = .25'),
 ('"#D8A47C"','"#CB9670"'),('dark="#CD9870"','dark="#BE8A64"'),('0.38, 0.25)','0.5, 0.08)')])
