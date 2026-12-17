"""Recursive strict comparison; numeric policies are explicit."""
from support import *
def compare(actual,expected,*,abs_tol=0.,rel_tol=0.,mapping='exact',numeric='int_float_exact_equal',path='$'):
    require(type(abs_tol) in (int,float) and type(rel_tol) in (int,float) and 0<=abs_tol<math.inf and 0<=rel_tol<math.inf,'INVALID_TOLERANCE')
    def bad(code,p=path,**extra):return {'matched':False,'failure_code':code,'mismatch_path':p,**extra}
    def good():return {'matched':True}
    if isinstance(actual,bool) or isinstance(expected,bool):
        return good() if type(actual)==type(expected) and actual==expected else bad('boolean_integer_type_mismatch')
    if isinstance(actual,dict) and isinstance(expected,dict):
        for k in sorted(expected.keys()-actual.keys()):return bad('missing_expected_key',path+'.'+k)
        if mapping=='exact':
            for k in sorted(actual.keys()-expected.keys()):return bad('unexpected_actual_key',path+'.'+k)
        pairs=[(actual[k],v,path+'.'+k) for k,v in expected.items()]
    elif isinstance(actual,(list,tuple)) and isinstance(expected,(list,tuple)):
        if len(actual)!=len(expected):return bad('sequence_length_mismatch',actual_length=len(actual),expected_length=len(expected))
        pairs=[(a,b,f'{path}[{i}]') for i,(a,b) in enumerate(zip(actual,expected))]
    elif type(actual) in (int,float) and type(expected) in (int,float):
        if not math.isfinite(actual) or not math.isfinite(expected):return bad('nonfinite')
        if numeric=='none' and type(actual)!=type(expected):return bad('type_mismatch')
        if numeric=='legacy_m08' and type(expected) is int:return good() if actual==expected else bad('value_mismatch')
        if numeric in ('int_to_float_for_approx','legacy_m08'):return good() if math.isclose(actual,expected,abs_tol=abs_tol,rel_tol=rel_tol) else bad('tolerance_exceeded')
        return good() if actual==expected else bad('value_mismatch')
    else:return good() if type(actual)==type(expected) and actual==expected else bad('value_mismatch')
    for a,b,p in pairs:
        r=compare(a,b,abs_tol=abs_tol,rel_tol=rel_tol,mapping=mapping,numeric=numeric,path=p)
        if not r['matched']:return r
    return good()
def evaluate(call,kwargs,expected,*,abs_tol=0,rel_tol=0,expected_error=None,project=None,actual_unit=None,expected_unit=None):
    try:actual=call(**kwargs)
    except Exception as e:
        hit=expected_error and type(e).__name__==expected_error['exception_type'] and expected_error.get('message_substring','') in str(e)
        return {'status':'PASS' if hit else 'ERROR','actual_result':None,'exception_type':type(e).__name__,'message':str(e)}
    if expected_error:return {'status':'FAIL','actual_result':actual}
    if expected_unit is not None and not units_match(actual_unit,expected_unit):return {'status':'FAIL','actual_result':actual,'failure_code':'unit_dimension_mismatch'}
    actual=project(actual) if project else actual
    return {'status':'PASS' if compare(actual,expected,abs_tol=abs_tol,rel_tol=rel_tol,numeric='int_to_float_for_approx')['matched'] else 'FAIL','actual_result':actual}
def accounting(status):
    require(status in ('PASS','FAIL','ERROR','SKIP','NOT_RUN'),'INVALID_STATUS')
    return {'status':status,'counted_as_pass':status=='PASS','ci_exit_code':0 if status=='PASS' else 1,'actual_result':None,'executed_at_utc':None}
def validate_record(record):
    schema_validate(record)
    if record['status']=='NOT_RUN':
        require(all(record.get(k) is None for k in ('actual_result','execution_evidence','executed_at_utc','execution_environment','actual_inputs')),'INVALID_NOT_RUN_EVIDENCE')
    elif record['status'] in ('PASS','FAIL','ERROR'):
        require(bool(record.get('execution_evidence')) and bool(record.get('executed_at_utc')) and bool(record.get('execution_environment')),'MISSING_EXECUTION_EVIDENCE')
    return record

def units_match(actual,expected):
    # v0.1 explicitly does not convert unit scales; compare curated descriptor semantics.
    return bool(actual and expected and actual.get('dimension')==expected.get('dimension') and actual.get('ucum')==expected.get('ucum') and actual.get('scale_type')==expected.get('scale_type'))
def sequence_guard(length,limit):
    if type(length) is not int or type(limit) is not int or not 0<=length<=limit:
        return {'status':'ERROR','failure_code':'resource_limit_exceeded','limit_violated':'sequence_length'}
    return {'status':'READY'}
def validate_case(case):
    schema_validate(case)
    require(case['contract_id']=='validation.case-spec.v0.1','SCHEMA_INVALID')
    x=case['expectation'];kind=x['kind'];keys={'value':'expected_result','error':'expected_error','invariant':'expected_invariant'}
    require(all(x.get(k) is None for k in keys.values() if k!=keys[kind]),'INVALID_EXPECTATION')
    if kind!='value':require(x.get(keys[kind]) is not None,'INVALID_EXPECTATION')
    return case
