# Phantom Claimer - Chrome Launcher
# Run this to start Chrome with CDP debugging enabled

# Kill any lingering Chrome processes
Write-Host "Closing any existing Chrome processes..." -ForegroundColor Yellow
taskkill /F /IM chrome.exe 2>$null
Start-Sleep -Seconds 2

# Launch Chrome with debugging port
$chromePath = "C:\Program Files\Google\Chrome\Application\chrome.exe"
$userDataDir = "$env:USERPROFILE\chrome_claimer"
$port = 9222

Write-Host "Launching Chrome with CDP on port $port..." -ForegroundColor Cyan
Write-Host "User data dir: $userDataDir" -ForegroundColor Gray
Start-Process $chromePath -ArgumentList "--remote-debugging-port=$port", "--user-data-dir=$userDataDir", "https://www.epicgames.com/store"

Start-Sleep -Seconds 3

# Verify port is listening
try {
    $response = Invoke-RestMethod -Uri "http://127.0.0.1:$port/json/version" -ErrorAction Stop
    Write-Host "`n[OK] Chrome CDP active on port $port" -ForegroundColor Green
    Write-Host "Browser: $($response.Browser)" -ForegroundColor Gray
    Write-Host "`nNext step: Login to Epic Games in Chrome, then run:" -ForegroundColor White
    Write-Host "  python claimer.py" -ForegroundColor Cyan
} catch {
    Write-Host "`n[!] Port $port not responding. Try again." -ForegroundColor Red
}
