# Windows: start the Spring AI app.   From the project folder:
#   powershell -ExecutionPolicy Bypass -File spring-copilot\run_spring.ps1
Set-Location $PSScriptRoot
if (-not (Test-Path ..\.env)) { Write-Host "No .env found in the project folder. Run the Day installer first."; exit 1 }
# Load GEMINI_API_KEY and the model names from .env into this window only
Get-Content ..\.env | ForEach-Object {
    if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2].Trim(), 'Process')
    }
}
& .\mvnw.cmd spring-boot:run
