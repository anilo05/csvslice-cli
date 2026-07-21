import io
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

import csvslice

SAMPLE = 'id,name,status\n1,Ada,active\n2,Grace,idle\n3,Linus,active\n'


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.input_path = Path(self.tempdir.name) / 'data.csv'
        self.output_path = Path(self.tempdir.name) / 'out.csv'
        self.input_path.write_text(SAMPLE, encoding='utf-8')

    def tearDown(self):
        self.tempdir.cleanup()

    def test_main_writes_output_file(self):
        code = csvslice.main(
            [
                str(self.input_path),
                '--where',
                'status=active',
                '--columns',
                'id,name',
                '--output',
                str(self.output_path),
            ]
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            self.output_path.read_text(encoding='utf-8'),
            'id,name\n1,Ada\n3,Linus\n',
        )

    def test_main_reports_invalid_predicate(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = csvslice.main(
                [str(self.input_path), '--where', 'status', '--columns', 'id']
            )
        self.assertEqual(code, 2)
        self.assertIn('COLUMN=VALUE', stderr.getvalue())


if __name__ == '__main__':
    unittest.main()
