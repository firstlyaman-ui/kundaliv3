"""Isolated regression for report wording and Saturn interval boundaries."""
import ast
import datetime as dt
from pathlib import Path
from types import SimpleNamespace as S
import unittest

ROOT = Path(__file__).resolve().parents[1]

def method(path, name, **context):
    source = ast.parse((ROOT / path).read_text())
    fn = next(node for node in ast.walk(source) if isinstance(node, ast.FunctionDef) and node.name == name)
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(path), 'exec'), context)
    return context[name]

class Accuracy(unittest.TestCase):
    def test_saturn_leaves_and_reenters(self):
        d=lambda x: dt.datetime(2025,1,x)
        periods=[(11,d(1),d(3),False),(10,d(3),d(6),True),
                 (11,d(6),d(9),False),(0,d(9),d(13),False)]
        status=method('kundali/analysis.py','saturn_status',saturn_segments=lambda *args: periods)
        base=dict(c=S(local=d(1)),tr={},ms=0)
        gap=status(S(now=d(3),**base))
        self.assertIsNone(gap['now'])
        self.assertEqual(gap['next'],[d(6),d(13)])
        self.assertEqual(gap['last'],[d(1),d(3)])
        active=status(S(now=d(9),**base))
        self.assertEqual(active['kind'],('sade',2))
        self.assertEqual(active['now'],[d(6),d(13)])

    def test_v7_uses_exclusive_ingress_boundary(self):
        d=lambda x: dt.datetime(2025,1,x)
        periods=[dict(start=d(1),end=d(3),sign=11,house=12),
                 dict(start=d(3),end=d(6),sign=0,house=1)]
        table=method('kundali/v7/tech.py','sade_sati_table',dt=dt,
                     _periods_in_houses=lambda *args: periods)
        self.assertEqual([r['active'] for r in table(S(sign=lambda p:0),d(1),d(3))],
                         [False, True])

    def test_yoga_paragraphs(self):
        for file in ('kundali/classic/report.py','kundali/report.py'):
            lines=(ROOT/file).read_text().splitlines()
            line=next(l.strip() for l in lines if "y=X['yoga']" in l)
            statement=ast.parse(line).body[1]
            expr=statement.value
            prefix=expr
            while isinstance(prefix,ast.BinOp): prefix=prefix.left
            html=eval(compile(ast.Expression(prefix),file,'eval'),
                      {'y':{'formal':['English','हिन्दी']},'g':str})
            self.assertEqual(html,'<p class="formal">English</p><p class="formal">हिन्दी</p>')

if __name__=='__main__': unittest.main()
