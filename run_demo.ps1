# PowerShell script to run server and two clients for a demo (runs in separate windows)
# Adjust paths to python if needed
$python = "python"
Start-Process -NoNewWindow -FilePath $python -ArgumentList "server.py"
Start-Sleep -Seconds 1
Start-Process -NoNewWindow -FilePath $python -ArgumentList "client.py --user alice"
Start-Process -NoNewWindow -FilePath $python -ArgumentList "client.py --user bob"
Write-Host "Launched server and two clients (check separate windows)."
