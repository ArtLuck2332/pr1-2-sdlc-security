"""Initial configuration review; not a general vulnerability scanner."""
from pathlib import Path
import ast
import json
p = Path('src/app.py')
s = p.read_text()
checks = {
    'source_parses': bool(ast.parse(s)),
    'loopback_binding_declared': "('127.0.0.1', args.port)" in s,
    'synthetic_data_declared': 'Synthetic records only' in s,
    'html_escaping_present': 'html.escape' in s,
    'sha256_present': 'hashlib.sha256' in s,
    'explicit_validation_present': "raise ValueError('Invalid status')" in s,
    'security_headers_present': 'Content-Security-Policy' in s,
}
print(json.dumps({'scope': 'source-level markers only', 'checks': checks}, indent=2))
