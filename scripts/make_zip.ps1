# Оқу жобасының бағдарламалық бөлігін қызметтік файлдарсыз мұрағаттау.
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$archivePath = Join-Path $projectRoot 'Club_Booking_System_SQL.zip'
$stagingPath = Join-Path ([System.IO.Path]::GetTempPath()) ([System.IO.Path]::GetRandomFileName())

try {
    New-Item -ItemType Directory -Path $stagingPath | Out-Null
    New-Item -ItemType Directory -Path (Join-Path $stagingPath 'sql') | Out-Null
    New-Item -ItemType Directory -Path (Join-Path $stagingPath 'scripts') | Out-Null

    $relativeFiles = @(
        'README.md',
        'sql/01_schema.sql',
        'sql/02_seed_data.sql',
        'sql/03_queries.sql',
        'sql/04_views_and_logic.sql',
        'scripts/make_zip.ps1'
    )

    foreach ($relativeFile in $relativeFiles) {
        $sourcePath = Join-Path $projectRoot $relativeFile
        $destinationPath = Join-Path $stagingPath $relativeFile
        Copy-Item -LiteralPath $sourcePath -Destination $destinationPath
    }

    if (Test-Path -LiteralPath $archivePath) {
        Remove-Item -LiteralPath $archivePath
    }

    $archiveItems = @(
        (Join-Path $stagingPath 'README.md'),
        (Join-Path $stagingPath 'sql'),
        (Join-Path $stagingPath 'scripts')
    )
    Compress-Archive -LiteralPath $archiveItems -DestinationPath $archivePath
    Write-Output "Мұрағат жасалды: $archivePath"
}
finally {
    if (Test-Path -LiteralPath $stagingPath) {
        Remove-Item -LiteralPath $stagingPath -Recurse -Force
    }
}
