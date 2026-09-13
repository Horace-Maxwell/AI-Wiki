import unittest
import nli as m


class NLITests(unittest.TestCase):
    def setUp(self):self.p=('atom','dog','Ada');self.q=('atom','animal','Ada')

    def test_identity_negation_and_unknown(self):
        self.assertEqual(m.infer([self.p],self.p)['label'],'entailment')
        self.assertEqual(m.infer([self.p],('not',self.p))['label'],'contradiction')
        self.assertEqual(m.infer([self.p],self.q)['label'],'neutral')

    def test_rule_application_does_not_allow_converse(self):
        rule=('all','x',('implies',('atom','dog','$x'),('atom','animal','$x')))
        self.assertEqual(m.infer([rule,self.p],self.q)['label'],'entailment')
        self.assertEqual(m.infer([rule,self.q],self.p)['label'],'neutral')

    def test_universal_has_no_existential_import(self):
        all_dog=('all','x',('implies',('atom','dog','$x'),('atom','animal','$x')))
        exists=('exists','x',('atom','dog','$x'))
        r=m.infer([all_dog],exists);self.assertEqual(r['label'],'neutral');self.assertIsNotNone(r['refutation_witness'])

    def test_role_reversal_breaks_lexical_shortcut(self):
        r=m.demo();self.assertEqual(r['cases']['role_reversal']['label'],'neutral')
        self.assertEqual(r['role_reversal_text']['shortcut'],'entailment')

    def test_inconsistent_premise_gets_separate_status(self):
        r=m.infer([self.p,('not',self.p)],self.q)
        self.assertEqual(r['label'],'inconsistent');self.assertEqual(r['premise_worlds'],0)
        self.assertIsNone(r['support_witness']);self.assertIsNone(r['refutation_witness'])

    def test_boolean_counts_from_truth_table(self):
        p=('atom','p','Ada');q=('atom','q','Ada');schema={'p':1,'q':1}
        for op,expected in [('and',1),('or',3),('implies',3)]:
            r=m.infer([], (op,p,q),domain=['Ada'],predicates=schema)
            self.assertEqual(r['total_worlds'],4);self.assertEqual(r['supporting_worlds'],expected)

    def test_quantifier_counts_and_witness_truth(self):
        ex=('exists','x',('atom','p','$x'));all_p=('all','x',('atom','p','$x'))
        r=m.infer([],ex,predicates={'p':1});self.assertEqual(r['supporting_worlds'],3)
        self.assertEqual(m.infer([],all_p,predicates={'p':1})['supporting_worlds'],1)
        domain,_,ids=m.setup(predicates={'p':1})
        self.assertTrue(m.evaluate(ex,r['support_witness'],domain,ids));self.assertFalse(m.evaluate(ex,r['refutation_witness'],domain,ids))

    def test_nested_relation_quantifiers(self):
        form=('all','x',('exists','y',('atom','r','$x','$y')))
        r=m.infer([],form,predicates={'r':2})
        self.assertEqual(r['supporting_worlds'],9);self.assertEqual(r['refuting_worlds'],7)

    def test_domain_and_predicate_order_do_not_change_labels(self):
        a=m.infer([self.p],self.q);b=m.infer([self.p],self.q,domain=['Bo','Ada'],predicates={'follows':2,'animal':1,'dog':1})
        for key in ('label','premise_worlds','supporting_worlds','refuting_worlds'):self.assertEqual(a[key],b[key])

    def test_rejects_unbound_variables_unknown_symbols_and_caps(self):
        for form in [('atom','dog','$x'),('atom','cat','Ada'),('atom','dog','Cy'),('not',),('xor',self.p,self.q)]:
            with self.assertRaises(ValueError):m.infer([],form)
        with self.assertRaises(ValueError):m.setup(domain='Ada')
        with self.assertRaises(ValueError):m.setup(domain=[])
        with self.assertRaises(ValueError):m.setup(domain=['Ada','Bo','Cy'])
        with self.assertRaises(ValueError):m.setup(predicates={'p':1.0})


if __name__=='__main__':unittest.main()
