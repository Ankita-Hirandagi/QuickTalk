# Set PATH for GitHub CLI
$env:Path += ";C:\Program Files\GitHub CLI"

# Start the auth process and send inputs
$proc = Start-Process -FilePath "gh" -ArgumentList "auth login","--hostname","github.com","--git-protocol","https","--scopes","repo","--web" -NoNewWindow -PassThru -Wait:$false

# Check if already authenticated
$authStatus = & gh auth status 2>&1
if ($authStatus -like "*github.com*") {
    Write-Host "Already authenticated"
} else {
    Write-Host "Please authenticate in the terminal window"
}
