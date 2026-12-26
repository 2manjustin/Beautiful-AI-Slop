"""box unwrap without any Blender operator: faces that point the same way and touch become one island, islands are packed in rows"""
import numpy as np
def unwrap(me,scale=(1,1,1),pad=.006):
    nf=len(me.polygons);nl=len(me.loops);n=np.empty(nf*3,np.float32);me.polygons.foreach_get('normal',n);n=n.reshape(-1,3)/np.array(scale);d=np.abs(n).argmax(1)*2+(np.take_along_axis(n,np.abs(n).argmax(1)[:,None],1)[:,0]>0)
    ls=np.empty(nf,np.int32);lt=np.empty(nf,np.int32);me.polygons.foreach_get('loop_start',ls);me.polygons.foreach_get('loop_total',lt);ei=np.empty(nl,np.int32);me.loops.foreach_get('edge_index',ei);vi=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',vi);v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)*np.array(scale)
    face=np.repeat(np.arange(nf),lt);corner=np.concatenate([np.arange(a,a+b) for a,b in zip(ls,lt)]) if nf else np.zeros(0,int);lf=np.empty(nl,np.int32);lf[corner]=face
    o=np.argsort(ei,kind='stable');a,b=o[:-1],o[1:];k=(ei[a]==ei[b])&(d[lf[a]]==d[lf[b]]);A,B=lf[a][k],lf[b][k]
    L=np.arange(nf)                      # labels by repeated minimum
    while True:
        m=L.copy();np.minimum.at(m,A,L[B]);np.minimum.at(m,B,L[A]);m=m[m]
        if (m==L).all(): break
        L=m
    ax=d//2;P=v[vi];x=np.where(ax[lf]==0,P[:,1],P[:,0]);y=np.where(ax[lf]==2,P[:,1],P[:,2]);_,I=np.unique(L,return_inverse=True);q=I[lf];K=I.max()+1
    lo=np.full((K,2),1e9);hi=np.full((K,2),-1e9);uv=np.stack([x,y],1).astype(np.float64)
    for c in(0,1): np.minimum.at(lo[:,c],q,uv[:,c]);np.maximum.at(hi[:,c],q,uv[:,c])
    s=np.maximum(hi-lo,1e-6);order=np.argsort(-s[:,1]);side=np.sqrt((s[:,0]*s[:,1]).sum())
    for _ in range(40):                  # grow the page until every row fits
        off=np.zeros((K,2));cx=cy=row=0.;g=pad*side
        for i in order:
            w,h=s[i]
            if cx and cx+w+g>side: cx=0;cy+=row+g;row=0
            off[i]=cx+g/2,cy+g/2;cx+=w+g;row=max(row,h)
        if cy+row+g<=side and s[:,0].max()+g<=side: break
        side*=1.06
    return ((uv-lo[q]+off[q])/side).astype(np.float32)
