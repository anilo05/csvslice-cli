import io
import tempfile
import unittest
from pathlib import Path

import csvslice


class EmptyOutputTests(unittest.TestCase):
    def test_header_is_written_when_no_rows_match(self):
        with tempfile.TemporaryDirectory() as tempdir:
            path = Path(tempdir) / 'data.csv'
            path.write_text('id,status\n1,idle\n', encoding='utf-8')
            output = io.StringIO()
            csvslice.slice_csv(path, output, [('status', 'active')], ['id'])
        self.assertEqual(output.getvalue(), 'id\n')


if __name__ == '__main__':
    unittest.main()
