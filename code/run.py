"""Exact finite latent-belief model and inverse polytope enumeration."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import argparse,hashlib,json,time
ROOT=Path(__file__).resolve().parents[1]
def enc(x):return str(x.numerator)+'/'+str(x.denominator)
def vector(xs):return [enc(x) for x in xs]
def sign(x):return (x>0)-(x<0)
def reduce_rows(matrix):
    a=[[F(v) for v in row] for row in matrix];piv=[];r=0
    for c in range(len(a[0])):
        k=next((i for i in range(r,len(a)) if a[i][c]),None)
        if k is None:continue
        a[r],a[k]=a[k],a[r];pivot=a[r][c];a[r]=[v/pivot for v in a[r]]
        for i in range(len(a)):
            if i!=r:
                x=a[i][c];a[i]=[u-x*v for u,v in zip(a[i],a[r])]
        piv.append(c);r+=1
        if r==len(a):break
    return a,piv

def solve(matrix,rhs):
    n=len(matrix[0]);rows,piv=reduce_rows([list(row)+[b] for row,b in zip(matrix,rhs)])
    if n in piv or len([x for x in piv if x<n])!=n:return None
    result=[F(0)]*n
    for row,c in zip(rows,piv):result[c]=row[-1]
    return result

def policies(states,q):
    plus=[[F(bit*q[i],sum(b*w for b,w in zip(v,q))) for i,bit in enumerate(v)] for v in states]
    minus=[[F((1-bit)*q[i],sum((1-b)*w for b,w in zip(v,q))) for i,bit in enumerate(v)] for v in states]
    return plus,minus

def forward(states,q,law):
    plus,minus=policies(states,q)
    V=[sum((mass*v[i] for mass,v in zip(law,states)),F(0)) for i in range(3)]
    G=[sum((mass*pi[i] for mass,pi in zip(law,plus)),F(0)) for i in range(3)]
    H=[sum((mass*pi[i] for mass,pi in zip(law,minus)),F(0)) for i in range(3)]
    residual=[]
    for i in range(3):
        yes=sum((mass*pi[i] for mass,v,pi in zip(law,states,plus) if v[i]),F(0))/V[i]
        no=sum((mass*pi[i] for mass,v,pi in zip(law,states,minus) if not v[i]),F(0))/(1-V[i])
        r=no/yes;assert V[i]/(1-V[i])==G[i]/H[i]*r;residual.append(r)
    assert sum(G)==sum(H)==1
    return V,G,H,residual

def classify(lo,hi):
    if lo>0:return 'positive'
    if hi<0:return 'negative'
    if lo==hi==0:return 'tie'
    if lo==0:return 'nonnegative'
    if hi==0:return 'nonpositive'
    return 'ambiguous'

def inverse(states,q,G,H):
    plus,minus=policies(states,q);A=[[F(1)]*6]+[[pi[i] for pi in plus] for i in range(3)]+[[pi[i] for pi in minus] for i in range(3)];b=[F(1)]+G+H
    _,piv=reduce_rows(A);rank=len(piv);verts=set()
    for support in combinations(range(6),rank):
        s=solve([[row[j] for j in support] for row in A],b)
        if s is None or min(s)<0:continue
        z=[F(0)]*6
        for j,x in zip(support,s):z[j]=x
        assert all(sum(x*y for x,y in zip(row,z))==target for row,target in zip(A,b));verts.add(tuple(z))
    assert verts,'no feasible vertex'
    verts=sorted(verts);marginals=[[sum((mass*v[i] for mass,v in zip(z,states)),F(0)) for i in range(3)] for z in verts]
    return rank,verts,marginals

def bounds(values):
    lo,hi=min(values),max(values);return {'lo':enc(lo),'hi':enc(hi),'lo_vertex':values.index(lo),'hi_vertex':values.index(hi)}

def run():
    inp=json.loads((ROOT/'study/inputs.json').read_text());seal=json.loads((ROOT/'study/seal.json').read_text())
    for file,h in seal['files'].items():assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==h
    states=inp['states'];cases=[]
    for qindex,q in enumerate(inp['frequency_weights']):
      for weights in inp['prior_integer_weights']:
        law=[F(w,sum(weights)) for w in weights];V,G,H,r=forward(states,q,law);rank,verts,vm=inverse(states,q,G,H);ratios=[g/h for g,h in zip(G,H)];pairs=[]
        for i,j in inp['pair_indices']:
            vals=[m[i]-m[j] for m in vm];bd=bounds(vals);pairs.append({'a':i,'b':j,'true_difference':enc(V[i]-V[j]),'raw_sign':sign(G[i]-G[j]),'adjusted_sign':sign(ratios[i]-ratios[j]),'true_sign':sign(V[i]-V[j]),'category':classify(min(vals),max(vals)),**bd})
        cases.append({'id':len(cases)+1,'q_index':qindex,'q':q,'prior_integer_weights':weights,'true_law':vector(law),'validator':vector(V),'generator':vector(G),'incorrect_generator':vector(H),'residual':vector(r),'adjusted_ratio':vector(ratios),'rank':rank,'vertices':[vector(v) for v in verts],'vertex_validators':[vector(v) for v in vm],'validator_bounds':[bounds([v[i] for v in vm]) for i in range(3)],'pairs':pairs})
    controls=[]
    for cardinality in [1,2]:
      for weights in inp['fixed_cardinality_control_weights']:
        law=[F(0)]*6;offset=0 if cardinality==1 else 3
        for j,w in enumerate(weights):law[offset+j]=F(w,sum(weights))
        V,G,H,r=forward(states,[1,1,1],law);ratios=[g/h for g,h in zip(G,H)];assert len(set(r))==1
        for i,j in inp['pair_indices']:assert sign(ratios[i]-ratios[j])==sign(V[i]-V[j])
        controls.append({'cardinality':cardinality,'weights':weights,'law':vector(law),'validator':vector(V),'generator':vector(G),'incorrect_generator':vector(H),'residual':vector(r)})
    def aggregate(rows):
        pairs=[pair for case in rows for pair in case['pairs']];cats={k:sum(x['category']==k for x in pairs) for k in ['positive','negative','tie','nonnegative','nonpositive','ambiguous']}
        return {'cases':len(rows),'pairs':len(pairs),'pair_categories':cats,'ambiguous_cases':sum(any(x['category']=='ambiguous' for x in c['pairs']) for c in rows),'raw_strict_reversals':sum(x['raw_sign']*x['true_sign']<0 for x in pairs),'adjusted_strict_reversals':sum(x['adjusted_sign']*x['true_sign']<0 for x in pairs),'adjusted_breaks_true_tie':sum(x['true_sign']==0 and x['adjusted_sign']!=0 for x in pairs),'adjusted_creates_tie':sum(x['true_sign']!=0 and x['adjusted_sign']==0 for x in pairs),'adjusted_exact_order_agreement':sum(x['true_sign']==x['adjusted_sign'] for x in pairs),'vertices':sum(len(x['vertices']) for x in rows)}
    return {'schema':'belief-fiber-results-v1','input_sha256':seal['files']['study/inputs.json'],'protocol_sha256':seal['files']['study/PROTOCOL.md'],'states':states,'frequency_weights':inp['frequency_weights'],'summary':aggregate(cases),'by_frequency':[aggregate([x for x in cases if x['q_index']==j]) for j in range(3)],'cases':cases,'fixed_cardinality_controls':controls}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',default=str(ROOT/'results/study.json'));a=ap.parse_args();t=time.monotonic();out=run();f=Path(a.output);f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(json.dumps({'summary':out['summary'],'by_frequency':out['by_frequency'],'seconds':time.monotonic()-t,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}))
