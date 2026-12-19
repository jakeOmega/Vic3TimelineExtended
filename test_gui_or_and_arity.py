"""The GUI's Or( ) and And( ) take exactly two arguments. Given more, the
engine logs an error at startup and drops the expression, so a `visible`
built on it shows the widget everywhere (PR 2800's late-era holdings chip
passed five to Or). Nest them instead: Or( Or( a, b ), c )."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CALL = re.compile(r'\b(Or|And)\(')


def arity_errors(text):
    """(line, name, argument count) for each Or/And call not given two."""
    out = []
    for m in CALL.finditer(text):
        i, depth, args = m.end(), 1, 1
        while i < len(text) and depth:
            c = text[i]
            if c in '([':
                depth += 1
            elif c in ')]':
                depth -= 1
            elif c == ',' and depth == 1:
                args += 1
            elif c == "'":
                end = text.find("'", i + 1)
                i = end if end > 0 else i
            elif c == '"':
                break   # the expression's string ended unbalanced; not ours to judge
            i += 1
        if not depth and args != 2:
            out.append((text.count('\n', 0, m.start()) + 1, m.group(1), args))
    return out


class OrAndArityTests(unittest.TestCase):
    def test_arity_errors_counts_top_level_commas(self):
        self.assertEqual(arity_errors("[Or( A('x, y'), B(c, d) )]"), [])
        self.assertEqual(arity_errors("[And( a, b, c )]"), [(1, 'And', 3)])
        self.assertEqual(arity_errors("[Or(\n a )]"), [(1, 'Or', 1)])

    def test_every_gui_or_and_takes_two(self):
        bad = []
        for path in sorted((ROOT / 'gui').rglob('*.gui')):
            text = path.read_text(encoding='utf-8-sig')
            for line, name, args in arity_errors(text):
                bad.append(f'{path.relative_to(ROOT)}:{line} {name} with {args}')
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
