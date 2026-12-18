"""Explicit opt-in numeric comparators. Default legacy compare remains unchanged."""
import math
from support import require

POLICIES={'exact.strict.v1','exact.int_float_compat.v1','float.isclose_symmetric_pep485.v1','float.isclose_asymmetric_ref.v1','float.isclose_additive_ref.v1','complex.modulus_symmetric.v1','complex.componentwise_symmetric.v1'}

def compare_policy(a,b,*,policy_id,abs_tol=0.,rel_tol=0.,mapping='exact',sequence='list_or_tuple',nonfinite='reject_fail'):
    require(policy_id in POLICIES,'INVALID_COMPARISON_POLICY')
    require(mapping in ('exact','subset_expected_legacy_m07') and sequence in ('list_or_tuple','strict_list') and nonfinite in ('reject_fail','allow_inf_sign_match'),'INVALID_COMPARISON_POLICY')
    require(type(abs_tol) in (int,float) and type(rel_tol) in (int,float) and math.isfinite(abs_tol) and math.isfinite(rel_tol) and abs_tol>=0 and 0<=rel_tol<1,'INVALID_TOLERANCE')
    def number(x):return type(x) in (int,float)
    def finite_num(x):return number(x) and (type(x) is int or math.isfinite(x))
    def scalar(x,y):
        if not finite_num(x) or not finite_num(y):
            return nonfinite=='allow_inf_sign_match' and type(x) is float and type(y) is float and math.isinf(x) and x==y
        if policy_id=='exact.strict.v1':return type(x)==type(y) and x==y
        if policy_id=='exact.int_float_compat.v1':return x==y
        if policy_id=='float.isclose_asymmetric_ref.v1':return abs(x-y)<=max(abs_tol,rel_tol*abs(y))
        if policy_id=='float.isclose_additive_ref.v1':return abs(x-y)<=abs_tol+rel_tol*abs(y)
        return math.isclose(x,y,abs_tol=abs_tol,rel_tol=rel_tol)
    def rec(x,y,path):
        no={'matched':False,'mismatch_path':path,'failure_code':'value_mismatch'}
        yes={'matched':True}
        if policy_id.startswith('complex.'):
            def parts(v):
                if isinstance(v,complex):return v.real,v.imag
                if isinstance(v,dict) and set(v)=={'real','imag'} and all(finite_num(z) for z in v.values()):return v['real'],v['imag']
            xp,yp=parts(x),parts(y)
            if xp is not None or yp is not None or any(isinstance(v,dict) and set(v)=={'real','imag'} for v in (x,y)):
                if not xp or not yp or not all(finite_num(z) for z in (*xp,*yp)):return no
                if policy_id=='complex.componentwise_symmetric.v1':hit=all(scalar(u,v) for u,v in zip(xp,yp))
                else:hit=math.hypot(xp[0]-yp[0],xp[1]-yp[1])<=max(abs_tol,rel_tol*max(math.hypot(*xp),math.hypot(*yp)))
                return yes if hit else no
        if number(x) and number(y):
            try:hit=scalar(x,y)
            except OverflowError:hit=False
            return yes if hit else no
        if isinstance(x,dict) and isinstance(y,dict):
            if not y.keys()<=x.keys() or (mapping=='exact' and x.keys()!=y.keys()):return no
            pairs=[(x[k],v,path+'.'+str(k)) for k,v in y.items()]
        elif isinstance(x,(tuple,list)) and isinstance(y,(tuple,list)):
            if len(x)!=len(y) or (sequence=='strict_list' and (type(x) is not list or type(y) is not list)):return no
            pairs=[(u,v,f'{path}[{i}]') for i,(u,v) in enumerate(zip(x,y))]
        else:return yes if type(x)==type(y) and x==y else no
        for u,v,p in pairs:
            result=rec(u,v,p)
            if not result['matched']:return result
        return yes
    return rec(a,b,'$')
