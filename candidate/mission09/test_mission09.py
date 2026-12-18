from test_support import *
from mission09 import *
eng=anchor('engineering','system-modeling');maths=anchor('mathematics','vectors-2d');energy=anchor('energy','energy-storage')
def check(c):
    i=c['input'];e=c.get('expected',c.get('expected_error'));n=int(c['id'][-3:]);a=c.get('abs_tol') or 0;r=c.get('rel_tol') or 0
    if n in (2,7,9):
        subset(compare(i['actual'],i['expected'],abs_tol=a,rel_tol=r),e);return
    if n==5:
        for k,expect in [('zero_abs_tol',e['zero_abs_tol_matches']),('explicit_abs_tol',e['explicit_abs_tol_matches'])]:
            assert compare(i['actual'],i['expected'],**i['subcase_'+k],numeric='int_to_float_for_approx')['matched']==expect
        return
    if n==8:
        ex=compare(i['actual'],i['expected']);sub=compare(i['actual'],i['expected'],mapping='subset')
        subset({'exact_policy_matched':ex['matched'],'exact_policy_failure_code':ex['failure_code'],'exact_policy_mismatch_path':ex['mismatch_path'],'legacy_m07_subset_policy_matched':sub['matched']},e);return
    if n==16:
        actual=math.fsum(i['observed_probabilities']);hit=compare(actual,e['expected_sum'],abs_tol=a,rel_tol=r,numeric='int_to_float_for_approx')['matched']
        subset({'observed_sum':actual,'invariant_satisfied':hit,'failure_code':'invariant_violation' if not hit else None}, {k:e[k] for k in ('observed_sum','invariant_satisfied','failure_code')},a,r);return
    if n==17:
        subset(sequence_guard(i['synthetic_oversized_input_descriptor']['inputs_length'],i['configured_max_sequence_length']),e);return
    if n==18:
        sk=accounting('SKIP');nr=accounting('NOT_RUN')
        subset({'skip_record_status':sk['status'],'skip_counted_as_pass':sk['counted_as_pass'],'skip_actual_result_is_null':sk['actual_result'] is None,'strict_ci_exit_nonzero_on_skip':sk['ci_exit_code']!=0,'not_run_record_status':nr['status'],'not_run_actual_result_is_null':nr['actual_result'] is None,'not_run_executed_at_utc_is_null':nr['executed_at_utc'] is None},e);return
    fn=c['target_ref']['callable_symbol'];call=(maths|eng|energy)[fn]
    if n==13:i={**i,'x0':float('nan')}
    if n in (10,11,13):result=evaluate(call,i,None,expected_error=e)
    else:result=evaluate(call,i,e,abs_tol=a,rel_tol=r,project=(lambda x:x[-1]) if n==4 else None,actual_unit=c.get('actual_declared_unit'),expected_unit=c.get('expected_units'))
    assert result['status']==c['expected_validation_outcome'],result
class Acceptance(unittest.TestCase):pass
install(Acceptance,check)
class SchemaRepair(unittest.TestCase):
    def test_both_examples(self):
        x=strict_load((ROOT/'schema_examples.json').read_bytes())
        validate_case(x['validation.case-spec.v0.1'])
        validate_record(x['validation.result-record.v0.1'])
    def test_invalid_expectation(self):
        x=strict_load((ROOT/'schema_examples.json').read_bytes())['validation.case-spec.v0.1']
        x['expectation']['expected_error']={'exception_type':'ValueError'}
        expect_error('INVALID_EXPECTATION',validate_case,x)
