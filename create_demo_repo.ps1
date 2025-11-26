# PowerShell script to create a demo repository for Auto-Maintainer-X testing
# This script creates a GitHub repo with sample code and feature branches

param(
    [string]$Username = "surajg-05",
    [string]$RepoName = "demo-auto-maintainer",
    [string]$GitHubToken = $env:GITHUB_TOKEN
)

if (-not $GitHubToken) {
    Write-Host "ERROR: GITHUB_TOKEN environment variable not set" -ForegroundColor Red
    exit 1
}

Write-Host "Creating demo repository: $Username/$RepoName" -ForegroundColor Cyan

# Step 1: Create repo on GitHub via API
Write-Host "`nStep 1: Creating repository on GitHub..." -ForegroundColor Yellow

$createRepoBody = @{
    name = $RepoName
    description = "Demo repo for Auto-Maintainer-X testing"
    public = $true
    auto_init = $true
} | ConvertTo-Json

$headers = @{
    Authorization = "token $GitHubToken"
    Accept = "application/vnd.github.v3+json"
}

try {
    $repoResponse = Invoke-RestMethod -Uri "https://api.github.com/user/repos" `
        -Method Post `
        -Headers $headers `
        -Body $createRepoBody `
        -ContentType "application/json"
    
    $cloneUrl = $repoResponse.clone_url
    Write-Host "✓ Repository created: $cloneUrl" -ForegroundColor Green
} catch {
    if ($_.Exception.Response.StatusCode -eq 422) {
        Write-Host "⚠ Repository already exists or error with creation" -ForegroundColor Yellow
        $cloneUrl = "https://github.com/$Username/$RepoName.git"
    } else {
        Write-Host "ERROR: Failed to create repository: $_" -ForegroundColor Red
        exit 1
    }
}

# Step 2: Clone and setup local repo
Write-Host "`nStep 2: Cloning repository locally..." -ForegroundColor Yellow

$tempDir = Join-Path $env:TEMP $RepoName
if (Test-Path $tempDir) {
    Remove-Item -Path $tempDir -Recurse -Force
}

git clone $cloneUrl $tempDir
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to clone repository" -ForegroundColor Red
    exit 1
}

cd $tempDir
Write-Host "✓ Repository cloned to: $tempDir" -ForegroundColor Green

# Step 3: Configure git
Write-Host "`nStep 3: Configuring git..." -ForegroundColor Yellow
git config user.email "demo@auto-maintainer-x.local"
git config user.name "Auto-Maintainer-X Demo"

# Step 4: Create main branch files
Write-Host "`nStep 4: Creating main branch code..." -ForegroundColor Yellow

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

$calcCode | Out-File -Encoding utf8 -FilePath "calculator.py"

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

$testCode | Out-File -Encoding utf8 -FilePath "test_calculator.py"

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

$readme | Out-File -Encoding utf8 -FilePath "README.md"

# Requirements file
$requirements = @'
pytest>=7.0.0
pytest-cov>=3.0.0
'@

$requirements | Out-File -Encoding utf8 -FilePath "requirements.txt"

# Create __init__.py to make it a package
"" | Out-File -Encoding utf8 -FilePath "__init__.py"

git add .
git commit -m "Initial commit: Basic calculator with tests"
git push origin main

Write-Host "✓ Main branch created with sample code" -ForegroundColor Green

# Step 5: Create feature branch 1 - Add power function
Write-Host "`nStep 5: Creating feature branch 1 (power function)..." -ForegroundColor Yellow

git checkout -b feature/add-power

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

$calcCodeV2 | Out-File -Encoding utf8 -FilePath "calculator.py"

git add calculator.py
git commit -m "Feature: Add power function for exponentiation"
git push origin feature/add-power

Write-Host "✓ Feature branch 1 created: feature/add-power" -ForegroundColor Green

# Step 6: Create feature branch 2 - Add modulo operation
Write-Host "`nStep 6: Creating feature branch 2 (modulo operation)..." -ForegroundColor Yellow

git checkout main
git checkout -b feature/add-modulo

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

$calcCodeV3 | Out-File -Encoding utf8 -FilePath "calculator.py"

git add calculator.py
git commit -m "Feature: Add modulo operation for remainder calculation"
git push origin feature/add-modulo

Write-Host "✓ Feature branch 2 created: feature/add-modulo" -ForegroundColor Green

# Step 7: Create feature branch 3 - Improve tests
Write-Host "`nStep 7: Creating feature branch 3 (improved tests)..." -ForegroundColor Yellow

git checkout main
git checkout -b feature/improve-tests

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

$testCodeV2 | Out-File -Encoding utf8 -FilePath "test_calculator.py"

git add test_calculator.py
git commit -m "Improvement: Expand test coverage with edge cases"
git push origin feature/improve-tests

Write-Host "✓ Feature branch 3 created: feature/improve-tests" -ForegroundColor Green

# Step 8: Return to main and summary
git checkout main

Write-Host "`n" + ("="*60) -ForegroundColor Cyan
Write-Host "✓ DEMO REPOSITORY CREATED SUCCESSFULLY!" -ForegroundColor Green
Write-Host ("="*60) -ForegroundColor Cyan

Write-Host "`nRepository Details:" -ForegroundColor Yellow
Write-Host "  URL: https://github.com/$Username/$RepoName"
Write-Host "  Clone: $cloneUrl"
Write-Host "  Local Path: $tempDir"

Write-Host "`nBranches Created:" -ForegroundColor Yellow
Write-Host "  - main (base branch with calculator + tests)"
Write-Host "  - feature/add-power (adds power function)"
Write-Host "  - feature/add-modulo (adds modulo operation)"
Write-Host "  - feature/improve-tests (expands test coverage)"

Write-Host "`nNext Steps:" -ForegroundColor Yellow
Write-Host "  1. Open your web UI: http://127.0.0.1:8000"
Write-Host "  2. Enter repo URL: https://github.com/$Username/$RepoName"
Write-Host "  3. Click 'Analyze Repository'"
Write-Host "  4. Select recommendations and create PRs"

Write-Host "`n" -ForegroundColor Cyan
