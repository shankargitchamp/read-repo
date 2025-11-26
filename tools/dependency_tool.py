# tools/dependency_tool.py
import json
import os
from typing import List

class DependencyTool:
    def scan_package_json(self, path: str) -> List[dict]:
        pkgfile = os.path.join(path, 'package.json')
        if not os.path.exists(pkgfile):
            return []
        with open(pkgfile) as f:
            pkg = json.load(f)
        deps = pkg.get('dependencies', {})
        return [{'pkg': k, 'current': v} for k, v in deps.items()]

    def scan_requirements(self, path: str) -> List[dict]:
        req = os.path.join(path, 'requirements.txt')
        if not os.path.exists(req):
            return []
        res = []
        with open(req) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                res.append({'pkg': line, 'current': None})
        return res
