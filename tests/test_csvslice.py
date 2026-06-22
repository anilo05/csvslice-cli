import io
import tempfile
import unittest
from pathlib import Path

import csvslice

SAMPLE = 'id,name,status\n1,Ada,active\n2,Grace,idle\n3,Linus,active\n'


class ParseTests(unittest.TestCase):
    def test_assignment_preserves_equals_in_value(self):
        self.assertEqual(csvslice.parse_assignment('note=a=b'), ('note', 'a=b'))

    def test_assignment_requires_equals(self):
        with self.assertRaises(csvslice.CsvSliceError):
            csvslice.parse_assignment('status')

    def test_columns_remove_duplicates(self):
        self.assertEqual(csvslice.parse_columns('id, name,id'), ['id', 'name'])

    def test_columns_reject_empty_item(self):
        with self.assertRaises(csvslice.CsvSliceError):
            csvslice.parse_columns('id,,name')


class SliceTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.input_path = Path(self.tempdir.name) / 'data.csv'
        self.input_path.write_text(SAMPLE, encoding='utf-8')

    def tearDown(self):
        self.tempdir.cleanup()

    def test_filters_and_projects(self):
        output = io.StringIO()
        csvslice.slice_csv(
            self.input_path,
            output,
            [('status', 'active')],
            ['id', 'name'],
        )
        self.assertEqual(output.getvalue(), 'id,name\n1,Ada\n3,Linus\n')

    def test_repeated_predicates_are_combined(self):
        output = io.StringIO()
        csvslice.slice_csv(
            self.input_path,
            output,
            [('status', 'active'), ('name', 'Ada')],
            ['id'],
        )
        self.assertEqual(output.getvalue(), 'id\n1\n')

    def test_unknown_projection_column_is_reported(self):
        with self.assertRaises(csvslice.CsvSliceError):
            csvslice.slice_csv(self.input_path, io.StringIO(), [], ['missing'])

    def test_unknown_predicate_column_is_reported(self):
        with self.assertRaises(csvslice.CsvSliceError):
            csvslice.slice_csv(
                self.input_path,
                io.StringIO(),
                [('missing', 'value')],
                ['id'],
            )


if __name__ == '__main__':
    unittest.main()
