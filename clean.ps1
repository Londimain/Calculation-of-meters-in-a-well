# ============================================================
#  clean.ps1 — очистка артефактов сборки PyInstaller и кэша Python.
#
#  Удаляется СРАЗУ, без подтверждения:
#    - build\, dist\, installer_output\
#    - __pycache__\ , *.pyc, *.pyo  (КРОМЕ .venv / .git / venv / env / node_modules)
#    - %TEMP%\kolodec_emoji_icon.ico
#
#  С ключом -All дополнительно: *.spec
#
#  НЕ удаляется: *.py, *.exe (включая publisher.exe), config.json, 
#                readings.json, version.json, ico\, .venv\, .git\
#
#  Использование:
#    .\clean.ps1 -WhatIf              # сухой прогон: показать, что было бы удалено
#    .\clean.ps1                      # удалить сразу
#    .\clean.ps1 -All                 # + *.spec
# ============================================================

[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [switch]$All
)

$ErrorActionPreference = 'SilentlyContinue'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $root

Write-Host ''
Write-Host '=== Очистка проекта ===' -ForegroundColor Cyan
Write-Host "Папка: $root"
Write-Host ''

# --- Страховка: это точно папка проекта? ---
$pyFiles = @(Get-ChildItem -LiteralPath $root -File -Filter '*.py')
if ($pyFiles.Count -eq 0) {
    Write-Host 'ОШИБКА: в папке нет *.py файлов. Похоже, это не папка проекта. Выход.' -ForegroundColor Red
    exit 1
}

# Папки, которые НЕ трогаем при рекурсивном поиске
$excludeDirs = @('\.venv\', '\venv\', '\env\', '\.git\', '\node_modules\', '\build\', '\dist\', '\installer_output\')

function Test-Excluded {
    param([string]$FullName)
    foreach ($pat in $excludeDirs) {
        if ($FullName -match [regex]::Escape($pat)) { return $true }
    }
    return $false
}

$removedCount = 0

# --- 1. build\, dist\ и installer_output\ (только в корне проекта) ---
foreach ($d in @('build', 'dist', 'installer_output')) {
    $full = Join-Path $root $d
    if (Test-Path -LiteralPath $full) {
        if ($PSCmdlet.ShouldProcess($full, 'Удалить папку')) {
            Remove-Item -LiteralPath $full -Recurse -Force
            Write-Host "  [OK] удалена папка: $d" -ForegroundColor Yellow
            $removedCount++
        }
    }
}

# --- 2. __pycache__ (кроме исключённых) ---
Get-ChildItem -LiteralPath $root -Recurse -Directory -Filter '__pycache__' |
    Where-Object { -not (Test-Excluded $_.FullName) } |
    ForEach-Object {
        if ($PSCmdlet.ShouldProcess($_.FullName, 'Удалить __pycache__')) {
            Remove-Item -LiteralPath $_.FullName -Recurse -Force
            Write-Host "  [OK] удалена: $($_.FullName)" -ForegroundColor DarkYellow
            $removedCount++
        }
    }

# --- 3. *.pyc / *.pyo (явная проверка расширения, кроме исключённых) ---
Get-ChildItem -LiteralPath $root -Recurse -File |
    Where-Object { $_.Extension -in '.pyc', '.pyo' -and -not (Test-Excluded $_.FullName) } |
    ForEach-Object {
        if ($PSCmdlet.ShouldProcess($_.FullName, 'Удалить файл')) {
            Remove-Item -LiteralPath $_.FullName -Force
            Write-Host "  [OK] удалён: $($_.FullName)" -ForegroundColor DarkYellow
            $removedCount++
        }
    }

# --- 4. Временная иконка ---
$tmpIcon = Join-Path $env:TEMP 'kolodec_emoji_icon.ico'
if (Test-Path -LiteralPath $tmpIcon) {
    if ($PSCmdlet.ShouldProcess($tmpIcon, 'Удалить временный файл')) {
        Remove-Item -LiteralPath $tmpIcon -Force
        Write-Host "  [OK] удалена временная иконка" -ForegroundColor DarkYellow
        $removedCount++
    }
}

# --- 5. *.spec (с -All) ---
if ($All) {
    Get-ChildItem -LiteralPath $root -File -Filter '*.spec' |
        ForEach-Object {
            if ($PSCmdlet.ShouldProcess($_.FullName, 'Удалить *.spec')) {
                Remove-Item -LiteralPath $_.FullName -Force
                Write-Host "  [OK] удалён: $($_.Name)" -ForegroundColor Yellow
                $removedCount++
            }
        }
}

Write-Host ''
Write-Host "=== Готово. Удалено объектов: $removedCount. ===" -ForegroundColor Green
Write-Host "=== Сохранены: *.py, *.exe (в корне), config.json, readings.json, version.json, ico\ и .venv\ ===" -ForegroundColor Green
Write-Host ''