"""Verify packaged and staged paired Android app is current and inline CSP hashes match."""
import base64,hashlib,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for directory in [root/'android/assets',root/'stage/android/assets']:
    if not directory.exists():continue
    html=(directory/'desktop/index.html').read_text(encoding='utf-8')
    assert 'Trading Command Center' in html
    assert 'Workspace account' in html
    assert 'Market structure and planned setup reviewed' in html
    for body in re.findall(r'<script[^>]*>(.*?)</script>',html,re.S):
        hash="'sha256-"+base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()+"'"
        assert hash in html
    for f in ['pair.html','match.html','terminal-chart.html','sql-wasm.wasm','appearance.js','terminal.js']:
        assert (directory/f).is_file(),f
    print('PASS: latest embedded workspace, existing mobile assets and CSP:',directory.relative_to(root))
