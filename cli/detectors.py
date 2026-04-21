
import json
import re
from pathlib import Path

def detect_python_version(repo_path):
    pyver_file = repo_path / '.python-version'
    if pyver_file.exists():
        return pyver_file.read_text().strip()
    
    runtime = repo_path / 'runtime.txt'
    if runtime.exists():
        txt = runtime.read_text()
        m = re.search(r'python-([\d.]+)', txt)
        if m: return m.group(1)
    
    setup = repo_path / 'setup.py'
    if setup.exists():
        content = setup.read_text()
        if 'python_requires' in content:
            m = re.search(r"python_requires=[\"']>=([\d.]+)", content)
            if m: return m.group(1)
        if 'Flask' in content:
            if '0.12' in content or '0.11' in content or '0.10' in content:
                return '2.7'
            if '0.' in content or '1.0' in content:
                return '3.6'
    
    if (repo_path / 'manage.py').exists():
        req = repo_path / 'requirements.txt'
        if req.exists():
            txt = req.read_text().lower()
            if 'django==1.' in txt or 'django<2' in txt:
                return '3.6'
            if 'django==1.4' in txt or 'django==1.5' in txt:
                return '2.7'
    
    return '3.8'

def detect_node_version(repo_path):
    pkg = repo_path / 'package.json'
    if not pkg.exists():
        return None
    try:
        data = json.loads(pkg.read_text())
        engines = data.get('engines', {})
        node_ver = engines.get('node', '')
        m = re.search(r'(\d+)', node_ver)
        if m:
            major = int(m.group(1))
            if major <= 6: return '6'
            if major <= 10: return '10'
            if major <= 14: return '14'
            return '18'
    except: pass
    return '14'

def detect_ruby_version(repo_path):
    ruby_ver = repo_path / '.ruby-version'
    if ruby_ver.exists():
        return ruby_ver.read_text().strip()
    gemfile = repo_path / 'Gemfile'
    if gemfile.exists():
        content = gemfile.read_text()
        m = re.search(r"ruby ['\"]([\d.]+)", content)
        if m: return m.group(1)
    return None

def detect_language(repo_path):
    repo_path = Path(repo_path)
    
    if (repo_path / 'setup.py').exists() or (repo_path / 'requirements.txt').exists() or (repo_path / 'pyproject.toml').exists():
        return 'python', detect_python_version(repo_path)
    
    if (repo_path / 'package.json').exists():
        return 'node', detect_node_version(repo_path)
    
    if (repo_path / 'Gemfile').exists():
        return 'ruby', detect_ruby_version(repo_path)
    
    if (repo_path / 'composer.json').exists():
        return 'php', '7.4'
    
    if (repo_path / 'go.mod').exists():
        return 'go', '1.18'
    
    return 'python', '3.8'
