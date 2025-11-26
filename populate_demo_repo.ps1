# PowerShell script to populate the demo repository with sample code and feature branches
# Run this after the repo has been created on GitHub

param(
    [string]$Username = "surajg-05",
    [string]$RepoName = "demo-auto-maintainer"
)

Write-Host "Populating demo repository: $Username/$RepoName" -ForegroundColor Cyan

$cloneUrl = "https://github.com/$Username/$RepoName.git"
$tempDir = Join-Path $env:TEMP $RepoName

# Step 1: Check if repo exists locally, if not clone it
if (-not (Test-Path $tempDir)) {
    Write-Host "`nCloning repository..." -ForegroundColor Yellow
    git clone $cloneUrl $tempDir
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to clone repository" -ForegroundColor Red
        exit 1
    }
}

cd $tempDir
Write-Host "✓ Working directory: $tempDir" -ForegroundColor Green

# Step 2: Configure git
Write-Host "`nConfiguring git..." -ForegroundColor Yellow
git config user.email "demo@auto-maintainer-x.local"
git config user.name "Auto-Maintainer-X Demo"

# Step 3: Create main branch files
Write-Host "`nStep 1: Creating main branch with base code..." -ForegroundColor Yellow

# Calculator main code
$calcCode = @'
"""
Simple Calculator Module

Basic arithmetic operations with error handling.
"""

def add(a, b):
    """Add two numbers."""
    return a + b


def subtract(a, b):
    """Subtract b from a."""
    return a - b


def multiply(a, b):
    """Multiply two numbers."""
    return a * b


def divide(a, b):
    """Divide a by b."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
'@

$calcCode | Out-File -Encoding utf8 -FilePath "calculator.py" -Force

# Test file
$testCode = @'
"""Test cases for calculator module."""

import unittest
from calculator import add, subtract, multiply, divide


class TestCalculator(unittest.TestCase):
    """Test suite for calculator functions."""

    def test_add(self):
        """Test addition."""
        self.assertEqual(add(5, 3), 8)
        self.assertEqual(add(-1, 1), 0)

    def test_subtract(self):
        """Test subtraction."""
        self.assertEqual(subtract(10, 3), 7)
        self.assertEqual(subtract(5, 5), 0)

    def test_multiply(self):
        """Test multiplication."""
        self.assertEqual(multiply(4, 5), 20)
        self.assertEqual(multiply(-2, 3), -6)

    def test_divide(self):
        """Test division."""
        self.assertEqual(divide(10, 2), 5.0)
        self.assertEqual(divide(7, 2), 3.5)

    def test_divide_by_zero(self):
        """Test division by zero raises error."""
        with self.assertRaises(ValueError):
            divide(5, 0)


if __name__ == '__main__':
    unittest.main()
'@

$testCode | Out-File -Encoding utf8 -FilePath "test_calculator.py" -Force

# README
$readme = @'
# Demo Calculator - Auto-Maintainer-X Test Repository

A simple Python calculator application for demonstrating Auto-Maintainer-X capabilities.

## Purpose

This repository serves as a test case for the Auto-Maintainer-X project, showcasing:
- Code analysis and recommendations
- PR ranking and evaluation
- Test coverage assessment
- Security scanning

## Features

- ✓ Basic arithmetic: add, subtract, multiply, divide
- ✓ Error handling for edge cases
- ✓ Comprehensive unit tests
- ✓ Clean code structure

## Installation

```bash
pip install -r requirements.txt
```

## Running Tests

```bash
python -m unittest test_calculator.py -v
```

## Usage

```python
from calculator import add, subtract, multiply, divide

# Perform calculations
result = add(10, 5)           # 15
result = divide(20, 4)        # 5.0
```

## Contributing

Submit pull requests with improvements!

## License

MIT
'@

$readme | Out-File -Encoding utf8 -FilePath "README.md" -Force

# Requirements file
$requirements = @'
pytest>=7.0.0
pytest-cov>=3.0.0
'@

$requirements | Out-File -Encoding utf8 -FilePath "requirements.txt" -Force

# Create __init__.py to make it a package
"" | Out-File -Encoding utf8 -FilePath "__init__.py" -Force

# Commit to main
Write-Host "  Committing main branch..." -ForegroundColor Gray
git add .
git commit -m "Initial commit: Basic calculator with tests"
git push origin main

Write-Host "✓ Main branch populated" -ForegroundColor Green

# Step 4: Create feature branch 1 - Add power function
Write-Host "`nStep 2: Creating feature/add-power branch..." -ForegroundColor Yellow

git checkout -b feature/add-power 2>$null
if ($LASTEXITCODE -ne 0) {
    git checkout feature/add-power
}

$calcCodeV2 = @'
"""
Simple Calculator Module

Basic arithmetic operations with error handling.
"""

def add(a, b):
    """Add two numbers."""
    return a + b


def subtract(a, b):
    """Subtract b from a."""
    return a - b


def multiply(a, b):
    """Multiply two numbers."""
    return a * b


def divide(a, b):
    """Divide a by b."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def power(a, b):
    """Raise a to the power of b."""
    return a ** b
'@

$calcCodeV2 | Out-File -Encoding utf8 -FilePath "calculator.py" -Force

Write-Host "  Committing changes..." -ForegroundColor Gray
git add calculator.py
git commit -m "Feature: Add power function for exponentiation"
git push origin feature/add-power

Write-Host "✓ Feature branch 1 created: feature/add-power" -ForegroundColor Green

# Step 5: Create feature branch 2 - Add modulo operation
Write-Host "`nStep 3: Creating feature/add-modulo branch..." -ForegroundColor Yellow

git checkout main
git checkout -b feature/add-modulo 2>$null
if ($LASTEXITCODE -ne 0) {
    git checkout feature/add-modulo
}

$calcCodeV3 = @'
"""
Simple Calculator Module

Basic arithmetic operations with error handling.
"""

def add(a, b):
    """Add two numbers."""
    return a + b


def subtract(a, b):
    """Subtract b from a."""
    return a - b


def multiply(a, b):
    """Multiply two numbers."""
    return a * b


def divide(a, b):
    """Divide a by b."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def modulo(a, b):
    """Compute a modulo b (remainder of division)."""
    if b == 0:
        raise ValueError("Cannot compute modulo by zero")
    return a % b
'@

$calcCodeV3 | Out-File -Encoding utf8 -FilePath "calculator.py" -Force

Write-Host "  Committing changes..." -ForegroundColor Gray
git add calculator.py
git commit -m "Feature: Add modulo operation for remainder calculation"
git push origin feature/add-modulo

Write-Host "✓ Feature branch 2 created: feature/add-modulo" -ForegroundColor Green

# Step 6: Create feature branch 3 - Improve tests
Write-Host "`nStep 4: Creating feature/improve-tests branch..." -ForegroundColor Yellow

git checkout main
git checkout -b feature/improve-tests 2>$null
if ($LASTEXITCODE -ne 0) {
    git checkout feature/improve-tests
}

$testCodeV2 = @'
"""Test cases for calculator module."""

import unittest
from calculator import add, subtract, multiply, divide


class TestCalculator(unittest.TestCase):
    """Test suite for calculator functions."""

    def test_add(self):
        """Test addition."""
        self.assertEqual(add(5, 3), 8)
        self.assertEqual(add(-1, 1), 0)
        self.assertEqual(add(0, 0), 0)
        self.assertEqual(add(-5, -3), -8)

    def test_subtract(self):
        """Test subtraction."""
        self.assertEqual(subtract(10, 3), 7)
        self.assertEqual(subtract(5, 5), 0)
        self.assertEqual(subtract(0, 10), -10)
        self.assertEqual(subtract(-5, -3), -2)

    def test_multiply(self):
        """Test multiplication."""
        self.assertEqual(multiply(4, 5), 20)
        self.assertEqual(multiply(-2, 3), -6)
        self.assertEqual(multiply(0, 100), 0)
        self.assertEqual(multiply(-2, -3), 6)

    def test_divide(self):
        """Test division."""
        self.assertEqual(divide(10, 2), 5.0)
        self.assertEqual(divide(7, 2), 3.5)
        self.assertEqual(divide(-10, 2), -5.0)
        self.assertEqual(divide(1, 1), 1.0)

    def test_divide_by_zero(self):
        """Test division by zero raises error."""
        with self.assertRaises(ValueError):
            divide(5, 0)

    def test_add_floats(self):
        """Test addition with floats."""
        self.assertAlmostEqual(add(1.5, 2.5), 4.0)

    def test_edge_cases(self):
        """Test edge cases."""
        self.assertEqual(add(0, 0), 0)
        self.assertEqual(multiply(0, 999), 0)


if __name__ == '__main__':
    unittest.main()
'@

$testCodeV2 | Out-File -Encoding utf8 -FilePath "test_calculator.py" -Force

Write-Host "  Committing changes..." -ForegroundColor Gray
git add test_calculator.py
git commit -m "Improvement: Expand test coverage with edge cases"
git push origin feature/improve-tests

Write-Host "✓ Feature branch 3 created: feature/improve-tests" -ForegroundColor Green

# Step 7: Return to main
git checkout main

Write-Host "`n" + ("="*70) -ForegroundColor Cyan
Write-Host "✓ DEMO REPOSITORY POPULATED SUCCESSFULLY!" -ForegroundColor Green
Write-Host ("="*70) -ForegroundColor Cyan

Write-Host "`nRepository Details:" -ForegroundColor Yellow
Write-Host "  URL: https://github.com/$Username/$RepoName"
Write-Host "  Local Path: $tempDir"

Write-Host "`nBranches Created:" -ForegroundColor Yellow
Write-Host "  ✓ main (base branch with calculator + tests)"
Write-Host "  ✓ feature/add-power (adds power function)"
Write-Host "  ✓ feature/add-modulo (adds modulo operation)"
Write-Host "  ✓ feature/improve-tests (expands test coverage)"

Write-Host "`nNext Steps for Testing:" -ForegroundColor Yellow
Write-Host "  1. Ensure GITHUB_TOKEN and GITHUB_USERNAME are set:"
Write-Host "     `$env:GITHUB_TOKEN = 'your-token'"
Write-Host "     `$env:GITHUB_USERNAME = 'surajg-05'"
Write-Host ""
Write-Host "  2. Start the web UI:"
Write-Host "     python webui/app.py"
Write-Host ""
Write-Host "  3. Open browser to http://127.0.0.1:8000"
Write-Host ""
Write-Host "  4. Enter repository URL:"
Write-Host "     https://github.com/$Username/$RepoName"
Write-Host ""
Write-Host "  5. Click 'Analyze Repository'"
Write-Host ""
Write-Host "  6. Review recommendations with checkboxes"
Write-Host ""
Write-Host "  7. Select which PRs to include and approve"
Write-Host ""
Write-Host "  8. Click 'Create PR to Owner Now' to submit to GitHub"

Write-Host "`n" -ForegroundColor Cyan
