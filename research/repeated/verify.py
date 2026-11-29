"""Compare regenerated aggregate JSON against the release reference."""
import json
import math
from pathlib import Path
import sys


def compare(a,b,path="$"):
    if isinstance(b,dict):
        assert isinstance(a,dict) and a.keys()==b.keys(), path
        for key,value in b.items():
            compare(a[key],value,f"{path}.{key}")
    elif isinstance(b,list):
        assert isinstance(a,list) and len(a)==len(b), path
        for i,(got,want) in enumerate(zip(a,b)):
            compare(got,want,f"{path}[{i}]")
    elif type(b) is float:
        assert type(a) in (int,float) and math.isclose(a,b,rel_tol=1e-6,abs_tol=1e-8), path
    else:
        assert type(a) is type(b) and a==b, path


if __name__=="__main__":
    actual,expected=[json.loads(Path(arg).read_text(encoding="utf-8-sig")) for arg in sys.argv[1:3]]
    compare(actual,expected)
    print("Aggregate results reproduced within documented tolerance.")
