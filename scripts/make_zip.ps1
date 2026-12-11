# Жобаның бастапқы коды мен құжаттарын қызметтік файлдарсыз мұрағаттау.
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$archivePath = Join-Path $projectRoot 'Club_Booking_System_Project.zip'
$stagingPath = Join-Path ([System.IO.Path]::GetTempPath()) ([System.IO.Path]::GetRandomFileName())
$include = @('README.md', 'package.json', 'package-lock.json', 'render.yaml', 'sql', 'server', 'public', 'docs', 'presentation', 'scripts', 'tests', '.github')
try {
    New-Item -ItemType Directory -Path $stagingPath | Out-Null
    foreach ($item in $include) {
        $source = Join-Path $projectRoot $item
        if (Test-Path -LiteralPath $source) {
            Copy-Item -LiteralPath $source -Destination (Join-Path $stagingPath $item) -Recurse
        }
    }
    Get-ChildItem -LiteralPath $stagingPath -Recurse -Force |
        Where-Object { $_.Name -in @('node_modules', '.git', '.env') } |
        Remove-Item -Recurse -Force
    if (Test-Path -LiteralPath $archivePath) { Remove-Item -LiteralPath $archivePath }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [System.IO.Compression.ZipFile]::CreateFromDirectory($stagingPath, $archivePath)
    Write-Output "Мұрағат жасалды: $archivePath"
}
finally {
    if (Test-Path -LiteralPath $stagingPath) { Remove-Item -LiteralPath $stagingPath -Recurse -Force }
}
