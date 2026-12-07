"""Independent affine-facet checker for exact same-observable belief fibers."""
from fractions import Fraction as Q
from itertools import combinations,product
from pathlib import Path
import json,hashlib,copy,time
ROOT=Path(__file__).resolve().parents[1]
def decode(xs):return tuple(Q(x) for x in xs)
def sgn(x):return int(x>0)-int(x<0)
def affine(matrix,target):
    # Forward elimination without normalized pivots; recover origin and directions by substitution.
    a=[list(map(Q,row))+[Q(b)] for row,b in zip(matrix,target)];pivot=[];r=0;n=len(matrix[0])
    for col in range(n):
        choices=[i for i in range(r,len(a)) if a[i][col]!=0]
        if not choices:continue
        k=choices[0];a[k],a[r]=a[r],a[k]
        for i in range(r+1,len(a)):
            coefficient=a[i][col]/a[r][col]
            for j in range(col,n+1):a[i][j]-=coefficient*a[r][j]
        pivot.append(col);r+=1
    assert all(any(row[:n]) or row[n]==0 for row in a),'inconsistent equations'
    free=[j for j in range(n) if j not in pivot]
    def back(values,homogeneous):
        z=[Q(0)]*n
        for j,value in values.items():z[j]=value
        for row,col in reversed(list(zip(a,pivot))):z[col]=((0 if homogeneous else row[-1])-sum(row[j]*z[j] for j in range(col+1,n)))/row[col]
        return tuple(z)
    origin=back({},False);directions=[back({j:Q(1)},True) for j in free]
    return origin,directions,len(pivot)
def small_solve(matrix,b):
    if not matrix:return ()
    base,directions,rank=affine(matrix,b)
    return base if not directions and rank==len(matrix[0]) else None

def kernel(states,q,law):
    pos=[];neg=[]
    for bits in states:
        eligible=[i for i in range(3) if bits[i]];other=[i for i in range(3) if not bits[i]]
        pos.append([Q(q[i],sum(q[j] for j in eligible)) if i in eligible else Q(0) for i in range(3)])
        neg.append([Q(q[i],sum(q[j] for j in other)) if i in other else Q(0) for i in range(3)])
    G=tuple(sum(mass*policy[i] for mass,policy in zip(law,pos)) for i in range(3));H=tuple(sum(mass*policy[i] for mass,policy in zip(law,neg)) for i in range(3));V=tuple(sum(mass for mass,bits in zip(law,states) if bits[i]) for i in range(3));A=[[Q(1)]*6]+[[row[i] for row in pos] for i in range(3)]+[[row[i] for row in neg] for i in range(3)]
    return V,G,H,A,pos,neg

def kind(a,b):
    if a==b==0:return 'tie'
    if a<0<b:return 'ambiguous'
    if a>0:return 'positive'
    if b<0:return 'negative'
    return 'nonnegative' if a==0 else 'nonpositive'

def validate(data):
    inp=json.loads((ROOT/'study/inputs.json').read_text());seal=json.loads((ROOT/'study/seal.json').read_text())
    for name,h in seal['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,'seal changed'
    assert data['input_sha256']==seal['files']['study/inputs.json'] and data['protocol_sha256']==seal['files']['study/PROTOCOL.md']
    assert data['states']==inp['states'] and data['frequency_weights']==inp['frequency_weights'];states=inp['states'];cohort=list(product(enumerate(inp['frequency_weights']),inp['prior_integer_weights']));assert len(data['cases'])==len(cohort)==189,'case missing'
    counts={'theorem_identities':0,'inverse_vertices':0,'sharp_pair_intervals':0,'scaled_frequency_controls':0,'reversal_controls':0,'fixed_cardinality_controls':0};allpairs=[]
    for case,((qi,q),weights) in zip(data['cases'],cohort):
        ident=len(allpairs)//3+1;assert (case['id'],case['q_index'],case['q'],case['prior_integer_weights'])==(ident,qi,q,weights),'cohort changed';law=tuple(Q(w,sum(weights)) for w in weights);assert decode(case['true_law'])==law
        V,G,H,A,pos,neg=kernel(states,q,law);assert (decode(case['validator']),decode(case['generator']),decode(case['incorrect_generator']))==(V,G,H),'observable mismatch';assert all(0<x<1 for x in V) and all(x>0 for x in G+H)
        for i in range(3):
            ep=sum(law[j]*pos[j][i] for j,bits in enumerate(states) if bits[i])/V[i];en=sum(law[j]*neg[j][i] for j,bits in enumerate(states) if not bits[i])/(1-V[i]);rr=en/ep;assert rr==Q(case['residual'][i]) and V[i]*H[i]==(1-V[i])*G[i]*rr;assert Q(case['adjusted_ratio'][i])==G[i]/H[i];counts['theorem_identities']+=1
        origin,basis,rank=affine(A,[Q(1)]+list(G)+list(H));assert rank==case['rank'];d=len(basis);found=set()
        for facets in combinations(range(6),d):
            try:t=small_solve([[direction[j] for direction in basis] for j in facets],[-origin[j] for j in facets])
            except AssertionError:continue
            if t is None:continue
            z=tuple(origin[j]+sum(t[k]*basis[k][j] for k in range(d)) for j in range(6))
            if min(z)>=0:found.add(z)
        verts=sorted(found);assert verts==[decode(z) for z in case['vertices']],'vertex set mismatch';assert verts
        marg=[]
        for z in verts:
            vv,gg,hh,*_=kernel(states,q,z);assert sum(z)==1 and min(z)>=0 and gg==G and hh==H,'infeasible witness';marg.append(vv)
        assert marg==[decode(v) for v in case['vertex_validators']];counts['inverse_vertices']+=len(verts)
        def check_range(bound,values,truth):
            low,high=min(values),max(values);assert Q(bound['lo'])==low and Q(bound['hi'])==high,'bound endpoint mismatch';assert bound['lo_vertex']==values.index(low) and bound['hi_vertex']==values.index(high),'bound witness mismatch';assert low<=truth<=high
            return low,high
        for i,bound in enumerate(case['validator_bounds']):check_range(bound,[m[i] for m in marg],V[i])
        assert len(case['pairs'])==3
        for pair,(i,j) in zip(case['pairs'],inp['pair_indices']):
            assert (pair['a'],pair['b'],Q(pair['true_difference']))==(i,j,V[i]-V[j]);lo,hi=check_range(pair,[v[i]-v[j] for v in marg],V[i]-V[j]);assert pair['category']==kind(lo,hi);assert (pair['raw_sign'],pair['adjusted_sign'],pair['true_sign'])==(sgn(G[i]-G[j]),sgn(G[i]/H[i]-G[j]/H[j]),sgn(V[i]-V[j]));allpairs.append(pair);counts['sharp_pair_intervals']+=1
        _,gg,hh,scaled,*_=kernel(states,[7*x for x in q],law);assert gg==G and hh==H and scaled==A;counts['scaled_frequency_controls']+=1
    lookup={(c['q_index'],tuple(c['prior_integer_weights'])):c for c in data['cases']};perm=[2,1,0,5,4,3]
    for c in data['cases']:
        qi=c['q_index'];mirror=lookup[(0 if qi==0 else 3-qi,tuple(c['prior_integer_weights'][j] for j in perm))]
        for field in ['validator','generator','incorrect_generator','residual']:assert c[field][::-1]==mirror[field]
        assert sorted(tuple(z[j] for j in perm) for z in c['vertices'])==sorted(tuple(z) for z in mirror['vertices']);counts['reversal_controls']+=1
    assert len(data['fixed_cardinality_controls'])==14
    for c,(card,weights) in zip(data['fixed_cardinality_controls'],product([1,2],inp['fixed_cardinality_control_weights'])):
        law=[Q(0)]*6;offset=(card-1)*3
        for j,w in enumerate(weights):law[offset+j]=Q(w,sum(weights))
        assert c['cardinality']==card and c['weights']==weights and decode(c['law'])==tuple(law);V,G,H,*_=kernel(states,[1,1,1],law);assert (decode(c['validator']),decode(c['generator']),decode(c['incorrect_generator']))==(V,G,H);r=decode(c['residual']);assert len(set(r))==1 and r[0]==Q(card,3-card)
        for i,j in inp['pair_indices']:assert sgn(G[i]/H[i]-G[j]/H[j])==sgn(V[i]-V[j])
        counts['fixed_cardinality_controls']+=1
    def stats(cases):
        pairs=[p for c in cases for p in c['pairs']]
        return {'cases':len(cases),'pairs':len(pairs),'pair_categories':{kind:sum(p['category']==kind for p in pairs) for kind in ['positive','negative','tie','nonnegative','nonpositive','ambiguous']},'ambiguous_cases':sum(any(p['category']=='ambiguous' for p in c['pairs']) for c in cases),'raw_strict_reversals':sum(p['raw_sign']*p['true_sign']<0 for p in pairs),'adjusted_strict_reversals':sum(p['adjusted_sign']*p['true_sign']<0 for p in pairs),'adjusted_breaks_true_tie':sum(p['true_sign']==0!=p['adjusted_sign'] for p in pairs),'adjusted_creates_tie':sum(p['true_sign']!=0==p['adjusted_sign'] for p in pairs),'adjusted_exact_order_agreement':sum(p['true_sign']==p['adjusted_sign'] for p in pairs),'vertices':sum(len(c['vertices']) for c in cases)}
    assert data['summary']==stats(data['cases']) and data['by_frequency']==[stats([c for c in data['cases'] if c['q_index']==qi]) for qi in range(3)],'summary mismatch'
    return counts
if __name__=='__main__':
    t=time.monotonic();data=json.loads((ROOT/'results/study.json').read_text());coverage=validate(data);mutants={}
    for name in ['observable','vertex-mass','bound-endpoint','missing-case']:
        d=copy.deepcopy(data)
        if name=='observable':d['cases'][0]['generator'][0]='999/1000'
        elif name=='vertex-mass':d['cases'][0]['vertices'][0][0]='-1/1'
        elif name=='bound-endpoint':d['cases'][0]['pairs'][0]['lo']='-99/1'
        else:d['cases'].pop()
        try:validate(d)
        except AssertionError as e:mutants[name]={'rejected':True,'reason':str(e)}
        else:raise AssertionError('surviving corruption '+name)
    out={'status':'passed','coverage':coverage,'corruptions':mutants,'seconds':time.monotonic()-t,'raw_sha256':hashlib.sha256((ROOT/'results/study.json').read_bytes()).hexdigest()};(ROOT/'analysis/validation.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
