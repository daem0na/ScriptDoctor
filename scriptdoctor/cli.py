import argparse
import ast
import json
import re
import shutil
import subprocess
from pathlib import Path

SKIP = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', 'dist', 'build'}

def scan(root):
    root = Path(root).resolve()
    issues = []
    def report(path, message, severity='error'):
        issues.append({'file': str(path.relative_to(root)), 'severity': severity, 'message': message})
    for path in sorted(root.rglob('*')):
        if any(p in SKIP for p in path.relative_to(root).parts) or not path.is_file() or path.is_symlink():
            continue
        if path.suffix not in {'.json', '.py', '.js', '.mjs', '.cjs', '.lua'}:
            continue
        try:
            source = path.read_text(encoding='utf-8-sig')
            if path.suffix == '.json':
                json.loads(source)
            elif path.suffix == '.py':
                ast.parse(source)
            elif path.suffix in {'.js', '.mjs', '.cjs'} and shutil.which('node'):
                result = subprocess.run(['node', '--check', str(path)], capture_output=True, text=True, timeout=10)
                if result.returncode:
                    report(path, result.stderr.strip()[:2000])
            if path.name == 'fxmanifest.lua':
                for field in ('fx_version', 'game'):
                    if not re.search(r'\b'+field+r'\s*[({\'\"]', source):
                        report(path, f'Missing or unrecognized {field} declaration', 'warning')
                for match in re.finditer(r'\b(?:client_script|server_script|shared_script|ui_page)\s+[\'\"]([^\'\"]+)[\'\"]', source):
                    target = match.group(1)
                    if target.startswith(('@','http://','https://')) or any(c in target for c in '*?[]'):
                        continue
                    if not (path.parent / target).is_file():
                        report(path, f'Referenced file not found: {target}', 'warning')
        except (SyntaxError, ValueError, OSError, subprocess.TimeoutExpired) as exc:
            report(path, str(exc))
    return issues

def main():
    parser = argparse.ArgumentParser(description='Check local scripts and FiveM manifests without executing project code.')
    parser.add_argument('path', nargs='?', default='.')
    parser.add_argument('--json', action='store_true', help='Output machine-readable diagnostics')
    args = parser.parse_args()
    if not Path(args.path).is_dir():
        parser.error('path must be a directory')
    issues = scan(args.path)
    if args.json:
        print(json.dumps(issues, indent=2))
    else:
        for issue in issues:
            print(f"{issue['severity'].upper()} {issue['file']}: {issue['message']}")
        print(f'{len(issues)} issue(s). JavaScript checks require Node.js. Lua syntax is not checked.')
    return int(any(i['severity'] == 'error' for i in issues))

if __name__ == '__main__':
    raise SystemExit(main())
