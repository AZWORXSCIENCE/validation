import unittest
from policies import compare_policy
from support import ContractError
class ExplicitPolicies(unittest.TestCase):
    def check(self,a,b,p,**kw):return compare_policy(a,b,policy_id=p,**kw)['matched']
    def test_exact_type(self):
        self.assertFalse(self.check(1,1.,'exact.strict.v1'))
        self.assertTrue(self.check(1,1.,'exact.int_float_compat.v1'))
        self.assertFalse(self.check(True,1,'exact.int_float_compat.v1'))
    def test_reference_asymmetry(self):
        p='float.isclose_asymmetric_ref.v1'
        self.assertTrue(self.check(90,100,p,rel_tol=.1))
        self.assertFalse(self.check(100,90,p,rel_tol=.1))
    def test_additive_bound(self):
        self.assertTrue(self.check(1.15,1,'float.isclose_additive_ref.v1',abs_tol=.1,rel_tol=.1))
        self.assertFalse(self.check(1.15,1,'float.isclose_asymmetric_ref.v1',abs_tol=.1,rel_tol=.1))
    def test_complex_box_and_modulus(self):
        x={'real':1+.8e-6,'imag':1+.8e-6};y={'real':1,'imag':1}
        self.assertTrue(self.check(x,y,'complex.componentwise_symmetric.v1',abs_tol=1e-6))
        self.assertFalse(self.check(x,y,'complex.modulus_symmetric.v1',abs_tol=1e-6))
    def test_nonfinite_and_sequence(self):
        p='exact.strict.v1'
        self.assertFalse(self.check(float('inf'),float('inf'),p))
        self.assertTrue(self.check(float('inf'),float('inf'),p,nonfinite='allow_inf_sign_match'))
        self.assertFalse(self.check(float('nan'),float('nan'),p,nonfinite='allow_inf_sign_match'))
        self.assertFalse(self.check((1,),[1],p,sequence='strict_list'))
    def test_unknown_policy(self):
        with self.assertRaises(ContractError):self.check(1,1,'typo')
