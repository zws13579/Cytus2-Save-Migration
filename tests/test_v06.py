import json
import struct
import unittest
from tools.compare_experiment import compare


def doc(**fields):
    body = b''.join(b'\x10' + k.encode() + b'\0' + struct.pack('<i', v) for k, v in fields.items())
    return struct.pack('<i', len(body) + 5) + body + b'\0'


class ExperimentTests(unittest.TestCase):
    def test_action_only(self):
        r = compare(doc(SEVolume=1), doc(SEVolume=1), doc(SEVolume=2))
        self.assertEqual(r['known_field_patterns']['identity_version_settings']['SEVolume']['pattern'], 'action_associated')
        self.assertTrue(r['baseline_repeat_equal'])
        self.assertFalse(r['causality_verified'])
        self.assertFalse(r['import_ready'])

    def test_noise_and_action(self):
        r = compare(doc(SEVolume=1, MusicVolume=2), doc(SEVolume=1, MusicVolume=3), doc(SEVolume=2, MusicVolume=3))
        self.assertEqual(r['pattern_counts']['repeat_only'], 1)
        self.assertEqual(r['pattern_counts']['action_associated'], 1)

    def test_return_and_drift(self):
        r = compare(doc(SEVolume=1, MusicVolume=1), doc(SEVolume=2, MusicVolume=2), doc(SEVolume=1, MusicVolume=3))
        self.assertEqual(r['pattern_counts']['returned_to_baseline'], 1)
        self.assertEqual(r['pattern_counts']['repeat_and_action'], 1)

    def test_unknown_and_missing(self):
        r = compare(doc(), doc(), doc(secret_unknown=99, Version=1))
        self.assertNotIn('secret_unknown', json.dumps(r))
        self.assertEqual(r['unknown_field_pattern_counts']['action_associated'], 1)
        self.assertEqual(r['known_field_patterns']['identity_version_settings']['Version']['types'], [None, None, 16])

    def test_same_input_does_not_prove_control(self):
        raw = doc(SEVolume=1)
        r = compare(raw, raw, raw)
        self.assertTrue(r['repeat_action_equal'])
        self.assertFalse(r['sample_provenance_verified'])
        self.assertFalse(r['migration_performed'])

    def test_invalid_sample(self):
        with self.assertRaises(ValueError):
            compare(doc(), b'bad', doc())

    def test_type_change(self):
        empty = doc()
        body = b'\x08SEVolume\0\x01'
        boolean = struct.pack('<i', len(body)+5) + body + b'\0'
        integer = doc(SEVolume=1)
        r = compare(empty, integer, boolean)
        self.assertEqual(r['known_field_patterns']['identity_version_settings']['SEVolume']['types'], [None, 16, 8])


if __name__ == '__main__':
    unittest.main()
