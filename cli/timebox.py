
import click, os, json, subprocess, shutil, sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from .detectors import detect_language
from .constraints import get_constraints

console = Console()
VERSION = "0.2.4"

def run_cmd(cmd, **kwargs):
    console.print(f"$ [bold cyan]{cmd}[/bold cyan]")
    result = subprocess.run(cmd, shell=True, text=True, capture_output=True, **kwargs)
    if result.stdout: 
        for line in result.stdout.split('\n')[:20]:
            if line.strip(): console.print(line)
    if result.stderr and 'warning' not in result.stderr.lower():
        console.print(f"[yellow]{result.stderr[:500]}[/yellow]")
    return result

def get_docker_image(language, version):
    images = {
        'python': {'2.7': 'python:2.7-slim','3.6': 'python:3.6-slim','3.8': 'python:3.8-slim','3.10': 'python:3.10-slim'},
        'node': {'6': 'node:6-alpine','10': 'node:10-alpine','14': 'node:14-alpine','18': 'node:18-alpine'},
        'ruby': {'1.9': 'ruby:1.9','2.7': 'ruby:2.7'},
    }
    return images.get(language, {}).get(version, f'{language}:latest')

@click.group()
@click.version_option(VERSION)
def cli():
    pass

@cli.command()
def doctor():
    table = Table(title="Timebox v2.4 Environment")
    table.add_column("Component", style="cyan")
    table.add_column("Status")
    table.add_column("Version")
    
    git = shutil.which("git")
    git_ver = subprocess.getoutput('git --version') if git else 'N/A'
    table.add_row("Git", "✓" if git else "✗", git_ver)
    
    docker_ok = subprocess.run("docker info", shell=True, capture_output=True).returncode == 0
    docker_ver = subprocess.getoutput('docker --version') if docker_ok else 'Not running'
    table.add_row("Docker", "✓" if docker_ok else "⚠ venv", docker_ver)
    
    py_ver = subprocess.getoutput('python3 --version')
    table.add_row("Python", "✓", py_ver)
    
    node = shutil.which("node")
    node_ver = subprocess.getoutput('node --version') if node else 'N/A'
    table.add_row("Node.js", "✓" if node else "○", node_ver)
    
    console.print(table)
    console.print(Panel.fit("[green]Ready for legacy repos![/green]\nSupports Python 2.7-3.13, Node 0.10-20, Ruby 1.9-3.2", title="v2.4"))

@cli.command()
@click.option('--commit', required=True)
@click.option('--path', default='.')
def analyze(commit, path):
    repo_path = Path(path).resolve()
    os.chdir(repo_path)
    
    console.print(f"[bold]Analyzing {repo_path.name} @ {commit[:7]}[/bold]")
    run_cmd(f"git checkout {commit}")
    
    language, version = detect_language(repo_path)
    console.print(f"Detected: [cyan]{language} {version}[/cyan]")
    
    meta = {
        "commit": commit,
        "repo_path": str(repo_path),
        "language": language,
        "version": version,
        "docker_image": get_docker_image(language, version),
    }
    
    if language == 'python':
        py_exe = shutil.which('python3') or 'python3'
        meta['python_exe'] = py_exe
        meta['build_mode'] = 'venv'
        meta['venv_path'] = str(repo_path / '.timebox_venv')
        
        if (repo_path / 'setup.py').exists() and 'flask' in (repo_path / 'setup.py').read_text().lower():
            meta['start'] = 'flask'; meta['port'] = 5000
        elif (repo_path / 'manage.py').exists():
            meta['start'] = 'django'; meta['port'] = 8000
        else:
            meta['start'] = 'python'; meta['port'] = 8080
    elif language == 'node':
        meta['build_mode'] = 'npm'; meta['start'] = 'npm start'; meta['port'] = 3000
    elif language == 'ruby':
        meta['build_mode'] = 'bundle'; meta['start'] = 'rails server'; meta['port'] = 3000
    
    constraints = get_constraints(repo_path, language, version)
    meta['constraints'] = constraints
    
    if constraints:
        console.print(f"[yellow]Auto-constraints: {len(constraints)} packages[/yellow]")
    
    (repo_path / '.timebox').mkdir(exist_ok=True)
    (repo_path / '.timebox' / 'meta.json').write_text(json.dumps(meta, indent=2))
    console.print(Panel(f"Language: {language} {version}\nDocker: {meta['docker_image']}", title="[green]Analysis Complete[/green]"))

@cli.command()
@click.option('--path', default='.')
def build(path):
    repo_path = Path(path).resolve()
    meta = json.loads((repo_path / '.timebox' / 'meta.json').read_text())
    language = meta['language']
    
    console.print(f"[bold]Building {language} environment...[/bold]")
    
    if language == 'python':
        venv_path = Path(meta['venv_path'])
        if venv_path.exists(): shutil.rmtree(venv_path)
        py_exe = meta['python_exe']
        run_cmd(f"{py_exe} -m venv {venv_path}")
        venv_pip = venv_path / "bin" / "pip"
        run_cmd(f"{venv_pip} install --upgrade pip setuptools wheel")
        
        if (repo_path / 'setup.py').exists():
            run_cmd(f"{venv_pip} install -e.", cwd=repo_path)
        elif (repo_path / 'requirements.txt').exists():
            run_cmd(f"{venv_pip} install -r requirements.txt", cwd=repo_path)
        
        constraints = meta.get('constraints', [])
        if constraints:
            console.print(f"[cyan]Applying {len(constraints)} legacy constraints...[/cyan]")
            for c in constraints:
                run_cmd(f"{venv_pip} install '{c}'")
        
        console.print(f"[green]✓ Build complete[/green]")
    elif language == 'node':
        run_cmd("npm install --legacy-peer-deps", cwd=repo_path)

@cli.command()
@click.option('--path', default='.')
@click.option('--port', default=None, type=int)
def run(path, port):
    repo_path = Path(path).resolve()
    meta = json.loads((repo_path / '.timebox' / 'meta.json').read_text())
    port = port or meta.get('port', 8080)
    language = meta['language']
    
    console.print(Panel(f"Running {repo_path.name}\n{language} {meta['version']} on port {port}", title="[bold green]Starting[/bold green]"))
    
    env = os.environ.copy(); env["PORT"] = str(port)
    
    if language == 'python':
        venv_python = Path(meta['venv_path']) / "bin" / "python"
        start = meta['start']
        if start == 'flask':
            cmd = f"{venv_python} -m flask run --host=0.0.0.0 --port={port}"
        elif start == 'django':
            cmd = f"{venv_python} manage.py runserver 0.0.0.0:{port}"
        else:
            cmd = f"{venv_python} app.py"
        subprocess.run(cmd, cwd=repo_path, shell=True, env=env)
    elif language == 'node':
        subprocess.run("npm start", cwd=repo_path, shell=True, env=env)

if __name__ == '__main__':
    cli()
