"""Independent enumeration, hand calculations, library contracts and fit checks."""
import itertools
import math
import random
import unittest
import numpy as np
import bpe
import sentencepiece_demo as spdemo
import unigram
import scaling


def enumerate_paths(text, prob):
    if not text:
        return [((), 1.0)]
    return [((piece,) + path, p * score)
            for piece, p in prob.items() if text.startswith(piece)
            for path, score in enumerate_paths(text[len(piece):], prob)]


class BPE(unittest.TestCase):
    def test_weighted_first_merge(self):
        rules, _, trace = bpe.train({"ab": 7, "ac": 1}, 1)
        self.assertEqual(rules, [("a", "b")])
        self.assertEqual(trace[0]["frequency"], 7)

    def test_overlaps_not_double_consumed(self):
        _, _, trace = bpe.train({"aaa": 1}, 1)
        self.assertEqual((trace[0]["frequency"], trace[0]["reduction"]), (2, 1))
        self.assertEqual(bpe.merge(tuple("aaaaa"), ("a", "a")), ("aa", "aa", "a"))

    def test_rank_beats_new_frequency(self):
        rules = [("a", "b"), ("b", "c")]
        self.assertEqual(bpe.encode("abc", rules, set("abc")), ("ab", "c", bpe.END))
        self.assertEqual(bpe.encode("abc", rules[::-1], set("abc")), ("a", "bc", bpe.END))

    def test_roundtrip_exhaustive(self):
        rules, alphabet, _ = bpe.train({"abab": 3, "baba": 2, "a": 1}, 10)
        for n in range(1, 7):
            for chars in itertools.product("ab", repeat=n):
                word = "".join(chars)
                self.assertEqual(bpe.decode(bpe.encode(word, rules, alphabet)), word)

    def test_deterministic_tie_and_decreasing_lengths(self):
        left = bpe.train({"ab": 1, "ac": 1}, 20)
        right = bpe.train({"ac": 1, "ab": 1}, 20)
        self.assertEqual(left, right)
        self.assertTrue(all(r["before"] > r["after"] for r in left[2]))

    def test_boundary_and_empty_budget(self):
        rules, alphabet, trace = bpe.train({"ab": 1}, 0)
        self.assertEqual((rules, trace), ([], []))
        self.assertEqual(bpe.encode("ab", rules, alphabet), ("a", "b", bpe.END))
        with self.assertRaises(ValueError): bpe.symbols("a b")

    def test_rejects_unsupported_inputs(self):
        for counts, steps in [({}, 1), ({"a": 0}, 1), ({"a": 1}, -1), ({"": 1}, 1)]:
            with self.assertRaises(ValueError): bpe.train(counts, steps)
        with self.assertRaises(ValueError): bpe.encode("雪", [], set("ab"))
        with self.assertRaises(ValueError): bpe.decode(["ab"])


class SentencePiece(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.default, cls.blob = spdemo.train()
        cls.identity, _ = spdemo.train(preserve=True)
        cls.bpe, _ = spdemo.train("bpe")

    def test_lossy_normalization(self):
        self.assertEqual(self.default.decode(self.default.encode("ＡI  lab")), "AI lab")
        self.assertEqual(self.default.encode("ＡI  lab"), self.default.encode("AI lab"))

    def test_identity_and_whitespace_flags(self):
        for text in ["ＡI  lab", " AI   lab ", "模型学习"]:
            self.assertEqual(self.identity.decode(self.identity.encode(text)), text)

    def test_two_algorithms_same_normalized_output(self):
        for processor in [self.default, self.bpe]:
            self.assertEqual(processor.decode(processor.encode("ＡI  lab")), "AI lab")
            self.assertEqual(processor.normalize("ＡI  lab"), "▁AI▁lab")

    def test_model_reload(self):
        restored = spdemo.spm.SentencePieceProcessor(model_proto=self.blob)
        for text in spdemo.CORPUS:
            self.assertEqual(restored.encode(text), self.default.encode(text))

    def test_ids_are_model_local(self):
        self.assertNotEqual(self.default.encode("AI lab"), self.bpe.encode("AI lab"))
        for processor in [self.default, self.bpe]:
            for i in processor.encode("AI lab"):
                self.assertEqual(processor.piece_to_id(processor.id_to_piece(i)), i)

    def test_character_coverage_not_all_unicode(self):
        row = spdemo.inspect(self.default, "AI 雪")
        self.assertEqual(row["unknowns"], 1)
        self.assertNotEqual(row["decoded"], "AI 雪")

    def test_vocab_limit_and_empty(self):
        self.assertLess(self.default.get_piece_size(), 48)
        self.assertLessEqual(self.bpe.get_piece_size(), 48)
        self.assertEqual(self.default.encode(""), [])
        self.assertEqual(self.default.decode([]), "")
        with self.assertRaises(ValueError): spdemo.train("invented")


class Unigram(unittest.TestCase):
    p = {"a": .4, "b": .3, "ab": .3}

    def test_hand_calculated_marginal_and_counts(self):
        counts, ll = unigram.expected_counts("ab", self.p)
        self.assertAlmostEqual(math.exp(ll), .42)
        for piece, expected in {"a": 2/7, "b": 2/7, "ab": 5/7}.items():
            self.assertAlmostEqual(counts[piece], expected)

    def test_forward_and_viterbi_against_enumeration(self):
        for n in range(6):
            for chars in itertools.product("ab", repeat=n):
                text = "".join(chars)
                paths = enumerate_paths(text, self.p)
                _, f, b = unigram.forward_backward(text, self.p)
                self.assertAlmostEqual(f[-1], sum(s for _, s in paths))
                self.assertAlmostEqual(f[-1], b[0])
                score, path = unigram.viterbi(text, self.p)
                self.assertAlmostEqual(math.exp(score), max(s for _, s in paths))
                self.assertEqual("".join(path), text)

    def test_expected_counts_against_enumeration(self):
        paths = enumerate_paths("abab", self.p)
        mass = sum(s for _, s in paths)
        counts, _ = unigram.expected_counts("abab", self.p)
        for piece in self.p:
            self.assertAlmostEqual(counts[piece], sum(path.count(piece)*s for path,s in paths)/mass)
        self.assertAlmostEqual(sum(len(piece)*v for piece,v in counts.items()), 4)

    def test_em_non_decreasing_and_hand_update(self):
        updated = unigram.em_step({"ab": 1}, self.p)
        self.assertAlmostEqual(updated["ab"], 5/9)
        self.assertAlmostEqual(updated["a"], 2/9)
        losses = unigram.demo()["training_nll"]
        self.assertTrue(all(a + 1e-12 >= b for a,b in zip(losses, losses[1:])))

    def test_tempering_and_sampling(self):
        for alpha in [.5, 1., 2.]:
            _, f, _ = unigram.forward_backward("ab", self.p, alpha)
            self.assertAlmostEqual(f[-1], .3**alpha + .12**alpha)
        rng = random.Random(7)
        count = sum(unigram.sample("ab", self.p, rng) == ("ab",) for _ in range(2000))
        self.assertLess(abs(count/2000 - 5/7), .04)

    def test_viterbi_need_not_choose_longest_piece(self):
        p = {"a": .45, "b": .45, "ab": .10}
        self.assertEqual(unigram.viterbi("ab", p)[1], ("a", "b"))

    def test_empty_and_missing_path(self):
        self.assertEqual(unigram.viterbi("", self.p), (0., ()))
        for fn in [unigram.forward_backward, unigram.viterbi]:
            with self.assertRaises(ValueError): fn("c", self.p)
        for p in [{"": 1.}, {"a": -.1, "b": 1.1}, {"a": .5}]:
            with self.assertRaises(ValueError): unigram.validate(p)
        with self.assertRaises(ValueError): unigram.lattice("a", self.p, 0)


class Scaling(unittest.TestCase):
    def test_exact_recovery(self):
        n = 2.**np.arange(6)
        fit = scaling.fit(n, 1.2 + 3/n**.5)
        self.assertAlmostEqual(fit["alpha"], .5)
        self.assertAlmostEqual(fit["floor"], 1.2)
        self.assertAlmostEqual(fit["amplitude"], 3.)

    def test_linear_normal_equations(self):
        n, y = scaling.measurements()
        fit = scaling.fit(n[:6], y[:6])
        residual = scaling.predict(n[:6], fit) - y[:6]
        self.assertAlmostEqual(float(sum(residual)), 0., places=10)
        self.assertAlmostEqual(float(residual @ (n[:6]**-fit["alpha"])), 0., places=10)

    def test_unit_conversion(self):
        n, y = scaling.measurements()
        fit = scaling.fit(n[:6], y[:6])
        converted = scaling.fit(n[:6]*1e6, y[:6])
        self.assertAlmostEqual(fit["alpha"], converted["alpha"])
        np.testing.assert_allclose(scaling.predict(n, fit), scaling.predict(n*1e6, converted), atol=1e-10)

    def test_known_fourfold_reduction(self):
        fit = {"floor":1.2, "amplitude":3., "alpha":.5}
        excess = scaling.predict([1,4,16], fit) - 1.2
        np.testing.assert_allclose(excess, [3., 1.5, .75])

    def test_heldout_and_regime_change(self):
        result = scaling.demo()
        self.assertLess(result["heldout_rmse"], .01)
        self.assertGreater(result["shifted_heldout_rmse"], .28)
        self.assertLess(result["zero_floor_alpha"], .3)

    def test_rejects_bad_measurements(self):
        for n,y in [([1,2],[1,2]),([1,1,2],[3,2,1]),([0,1,2],[3,2,1]),([1,2,3],[3,np.nan,1])]:
            with self.assertRaises(ValueError): scaling.fit(n,y)
        with self.assertRaises(ValueError): scaling.predict([0], {"floor":1.,"amplitude":1.,"alpha":.5})


if __name__ == "__main__":
    unittest.main()
