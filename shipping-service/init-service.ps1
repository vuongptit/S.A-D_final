param (
    [Parameter(Mandatory=$true)]
    [string]$ServiceName,

    [int]$Port = 8000
)

Write-Host "Initializing Django microservice: $ServiceName"
Write-Host "Port: $Port"

if ($ServiceName -notmatch "^[a-zA-Z0-9_-]+$") {
    Write-Host "Invalid service name. Use only letters, numbers, hyphen, or underscore."
    exit 1
}

if (!(Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "Created .env from .env.example"
    }
}

if (Test-Path "docker-compose.yml") {
    $content = Get-Content "docker-compose.yml" -Raw
    $content = $content -replace "container_name: .*", "container_name: $ServiceName"
    $content = $content -replace "- `"[0-9]+:8000`"", "- `"$Port`:8000`""
    $content = $content -replace "django-ms:", "$ServiceName:"
    Set-Content "docker-compose.yml" $content
    Write-Host "Updated docker-compose.yml"
}

if (Test-Path "app/views.py") {
    $content = Get-Content "app/views.py" -Raw
    $content = $content -replace '"service": ".*"', '"service": "' + $ServiceName + '"'
    Set-Content "app/views.py" $content
    Write-Host "Updated app/views.py"
}

if (Test-Path ".git") {
    Remove-Item -Recurse -Force ".git"
    Write-Host "Removed old .git"
}

git init
git add .
git commit -m "init $ServiceName"

Write-Host ""
Write-Host "Done."
Write-Host "Run with Docker:"
Write-Host "docker compose up --build"
Write-Host ""
Write-Host "Health check:"
Write-Host "http://localhost:$Port/api/health"