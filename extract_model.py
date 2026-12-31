"""Regenerate zakat_model.py (Python) and js_model.js (JavaScript fallback)
verbatim from simulasi_zakat.html, so the tests always run the code that the
web page runs.  Usage: python3 extract_model.py [simulasi_zakat.html]"""
import re, sys, pathlib
src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "simulasi_zakat.html")
html = src.read_text(encoding="utf-8")
py = re.search(r"const PY=`(.*?)`;", html, re.S).group(1)
js = re.search(r"function jsModel\(A,D,N,h,m\)\{.*?\n\}\n", html, re.S).group(0)
pathlib.Path("zakat_model.py").write_text(
    '"""Gate-level model of the zakat obligation check.\n'
    'Extracted verbatim from simulasi_zakat.html (constant PY). Do not edit by hand;\n'
    'run extract_model.py to regenerate."""\n' + py, encoding="utf-8")
pathlib.Path("js_model.js").write_text(js + "\nmodule.exports={jsModel};\n", encoding="utf-8")
print("zakat_model.py and js_model.js written from", src)
