"""Emit a UE5 header for small rigid-1 assets. One component per mesh. See references/targets.md."""
import json,sys
from pathlib import Path

def vector(v,scale=1):
    x,y,z = v
    return 'FVector('+','.join(format(i*scale,'.10g') for i in (z,-x,y))+')'

def emit(data):
    if data['format']!='rigid-1':
        raise ValueError("expected rigid-1")
    yield '''#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"

namespace AssetRecipe {
inline void BuildPart(int32 Part, UProceduralMeshComponent& Mesh) {
    switch (Part) {'''
    for i,node in enumerate(data['nodes']):
        if 'p' not in node:
            continue
        yield '    case %d: {'%i
        for field,key,scale in [('P','p',100),('N','n',1)]:
            yield '        const TArray<FVector> '+field+' = {'
            for v in node[key]:
                yield '            '+vector(v,scale)+','
            yield '        };'
        yield '''        TArray<int32> Indices;
        Indices.Reserve(P.Num());
        for (int32 I=0; I<P.Num(); ++I) Indices.Add(I);
        Mesh.CreateMeshSection(0,P,Indices,N,{},{},{},{},{},{},false);
        break;
    }'''
    yield '''    default: break;
    }
}
template<class AddNode> inline void Assemble(AddNode Add) {'''
    ids = {}
    for i,node in enumerate(data['nodes']):
        ids[node['name']] = i
        parent = -1 if node['parent'] is None else ids[node['parent']]
        color = ','.join(map(str,node.get('rgb',[1,1,1])))
        yield ('    Add(%d,%d,%s,%s,FLinearColor(%s,1),%s,%s);' %
               (i,parent,vector(node['at'],100),'true' if 'p' in node else 'false',
                color,node.get('metal',0),node.get('rough',1)))
    yield '}\n}'
if __name__=='__main__':
    Path(sys.argv[2]).write_text('\n'.join(emit(json.loads(Path(sys.argv[1]).read_text())))+'\n')
