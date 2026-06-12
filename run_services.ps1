# Script to run all microservices in separate terminals

$services = @(
    @{Name="user-service"; Port=8001; Path="user-service"},
    @{Name="product-service"; Port=8002; Path="product-service"},
    @{Name="cart-service"; Port=8003; Path="cart-service"},
    @{Name="order-service"; Port=8004; Path="order-service"}
)

Write-Host "Starting all services..." -ForegroundColor Green

foreach ($service in $services) {
    $servicePath = Join-Path $PSScriptRoot $service.Path
    Write-Host "Starting $($service.Name) on port $($service.Port)..." -ForegroundColor Yellow
    
    Start-Process powershell -ArgumentList @(
        "-NoExit",
        "-Command",
        "cd '$servicePath'; python manage.py runserver $($service.Port)"
    )
}

Write-Host "`nAll services started!" -ForegroundColor Green
Write-Host "user-service:    http://localhost:8001" -ForegroundColor Cyan
Write-Host "product-service: http://localhost:8002" -ForegroundColor Cyan
Write-Host "cart-service:    http://localhost:8003" -ForegroundColor Cyan
Write-Host "order-service:   http://localhost:8004" -ForegroundColor Cyan
Write-Host "`nPress any key to run tests..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

# Run tests
$testPath = Join-Path $PSScriptRoot "order-service\test_api.py"
Write-Host "`nRunning API tests..." -ForegroundColor Green
python $testPath
