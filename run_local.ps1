# Run this file from PowerShell to start the local Jekyll site with LiveReload.
param()

$ErrorActionPreference = 'Stop'
$siteRoot = $PSScriptRoot
$rubyCommand = Get-Command ruby.exe -ErrorAction SilentlyContinue
$rubyBins = @()

if ($rubyCommand) {
    $rubyBins += Split-Path -Parent $rubyCommand.Source
}

# RubyInstaller's default user installation location. This also works in an
# already-open VS Code terminal whose PATH predates the Ruby installation.
$rubyBins += 'C:\Ruby33-x64\bin'
$rubyBins += (Join-Path $env:LOCALAPPDATA 'Programs\Ruby33-x64\bin')

$rubyBin = $rubyBins |
    Select-Object -Unique |
    Where-Object { Test-Path -LiteralPath (Join-Path $_ 'ruby.exe') } |
    Select-Object -First 1

if (-not $rubyBin) {
    throw 'Ruby 3.3 was not found. Install Ruby+Devkit 3.3, then run this script again.'
}

$env:Path = "$rubyBin;$env:Path"
$rubyVersion = & (Join-Path $rubyBin 'ruby.exe') -e 'print RUBY_VERSION'
if ($LASTEXITCODE -ne 0 -or $rubyVersion -notmatch '^3\.3\.') {
    throw "This project requires Ruby 3.3; found $rubyVersion in $rubyBin"
}

$bundleCommand = Join-Path $rubyBin 'bundle.bat'
if (-not (Test-Path -LiteralPath $bundleCommand)) {
    throw "Bundler was not found in $rubyBin. Run 'gem install bundler' after installing Ruby."
}

Push-Location -LiteralPath $siteRoot
try {
    Write-Host "Ruby: $rubyVersion ($rubyBin)"
    Write-Host 'Checking Jekyll gems...'
    & $bundleCommand check
    if ($LASTEXITCODE -ne 0) {
        Write-Host 'Installing missing gems...'
        & $bundleCommand install
        if ($LASTEXITCODE -ne 0) {
            throw 'Bundler could not install the required gems.'
        }
    }

    Write-Host 'Starting http://localhost:4000/ with LiveReload on port 35729. Press Ctrl+C to stop.'
    & $bundleCommand exec jekyll serve --host 127.0.0.1 --port 4000 --livereload --livereload-port 35729 --trace
    if ($LASTEXITCODE -ne 0) {
        throw "Jekyll exited with code $LASTEXITCODE."
    }
}
finally {
    Pop-Location
}
