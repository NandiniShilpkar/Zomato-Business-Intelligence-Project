$root = Get-Location

Write-Host "`n========== PROJECT FILE AUDIT =========="

$folders = @(
    "data\raw",
    "data\processed",
    "data\cleaned",
    "data\reports",
    "sql",
    "src",
    "notebooks",
    "models",
    "reports",
    "powerbi",
    "images",
    "documentation",
    "tests"
)

foreach ($folder in $folders) {
    $path = Join-Path $root $folder

    if (Test-Path $path) {
        $files = Get-ChildItem $path -Recurse -File
        Write-Host "`n$folder : $($files.Count) files"

        $files | Group-Object Extension |
            Select-Object Name, Count |
            Format-Table -AutoSize
    }
    else {
        Write-Host "`n$folder : MISSING"
    }
}

Write-Host "`n========== SQL AUDIT =========="

$sqlFiles = Get-ChildItem .\sql -Filter *.sql -File -ErrorAction SilentlyContinue

foreach ($file in $sqlFiles) {
    $content = Get-Content $file.FullName -Raw

    $queryCount = ([regex]::Matches(
        $content, '(?im)^\s*(SELECT|WITH)\b'
    )).Count

    $viewCount = ([regex]::Matches(
        $content, '(?im)\bCREATE\s+(OR\s+REPLACE\s+)?VIEW\b'
    )).Count

    $indexCount = ([regex]::Matches(
        $content, '(?im)\bCREATE\s+(UNIQUE\s+)?INDEX\b'
    )).Count

    Write-Host "$($file.Name): Queries=$queryCount Views=$viewCount Indexes=$indexCount"
}

Write-Host "`n========== NOTEBOOK AND CHART AUDIT =========="

$notebooks = Get-ChildItem .\notebooks -Filter *.ipynb -File -ErrorAction SilentlyContinue
Write-Host "Notebook files: $($notebooks.Count)"

$charts = Get-ChildItem .\images -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $_.Extension -match '\.(png|jpg|jpeg|svg)$' }

Write-Host "Image/chart files: $($charts.Count)"

Write-Host "`n========== MODEL AND REPORT FILES =========="

Get-ChildItem .\models, .\data\reports, .\reports -Recurse -File -ErrorAction SilentlyContinue |
    Select-Object FullName, Length |
    Format-Table -AutoSize

Write-Host "`n========== POWER BI FILES =========="

Get-ChildItem .\powerbi -Filter *.pbix -File -ErrorAction SilentlyContinue |
    Select-Object Name, Length |
    Format-Table -AutoSize

Write-Host "`n========== ROOT DOCUMENTATION =========="

$docs = @(
    "README.md",
    "requirements.txt",
    "documentation\Zomato_BI_Project_PRD.docx"
)

foreach ($doc in $docs) {
    Write-Host "$doc : $(Test-Path $doc)"
}

Write-Host "`n========== AUDIT COMPLETE =========="
