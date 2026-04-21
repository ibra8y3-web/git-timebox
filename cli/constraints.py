
CONSTRAINTS = {
    'flask-0.10': [
        'Flask==0.10.1',
        'Jinja2==2.7.3',
        'Werkzeug==0.9.6',
        'itsdangerous==0.24',
        'MarkupSafe==0.23',
        'click==6.7',
    ],
    'flask-0.12': [
        'Jinja2<3.0',
        'Werkzeug<1.0',
        'itsdangerous<2.1',
        'click<8.0',
        'MarkupSafe<2.1',
    ],
    'django-1.4': [
        'Django==1.4.22',
        'pytz==2019.3',
        'sqlparse==0.2.4',
    ],
    'django-1.11': [
        'Django==1.11.29',
        'pytz<2020',
        'sqlparse<0.3',
    ],
    'requests-old': [
        'urllib3<1.25',
        'chardet<4.0',
        'idna<3.0',
    ]
}

def get_constraints(repo_path, language, version):
    from pathlib import Path
    repo_path = Path(repo_path)
    constraints = []
    
    if language == 'python':
        setup = repo_path / 'setup.py'
        req = repo_path / 'requirements.txt'
        content = ''
        if setup.exists(): content += setup.read_text()
        if req.exists(): content += req.read_text()
        content = content.lower()
        
        if 'flask' in content:
            if '0.10' in content or '0.11' in content:
                constraints.extend(CONSTRAINTS['flask-0.10'])
            elif '0.12' in content:
                constraints.extend(CONSTRAINTS['flask-0.12'])
        
        if 'django' in content:
            if '1.4' in content or '1.5' in content or '1.6' in content:
                constraints.extend(CONSTRAINTS['django-1.4'])
            elif '1.11' in content or '1.8' in content or '1.9' in content or '1.10' in content:
                constraints.extend(CONSTRAINTS['django-1.11'])
        
        if 'requests' in content:
            constraints.extend(CONSTRAINTS['requests-old'])
    
    return list(set(constraints))
