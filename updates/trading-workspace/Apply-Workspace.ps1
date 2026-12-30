param([ValidateSet('Install','Restore')][string]$Mode='Install',
      [string]$InstallRoot=(Join-Path $env:LOCALAPPDATA 'Programs\FX Trading Journal Desktop'))
$ErrorActionPreference='Stop'
$versionDir=Join-Path $InstallRoot 'versions\7.1.11'
$state=Join-Path $env:LOCALAPPDATA 'FXJournalWeb'
$python=Join-Path $versionDir 'python\python.exe'
$update=Join-Path $PSScriptRoot 'Update-Workspace.py'
function CheckStopped {
    if(Get-Process -Name JournalHost -ErrorAction SilentlyContinue){throw 'Close FX Journal, then Start > Stop Journal and retry.'}
    $running=Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" | Where-Object {$_.ExecutablePath -and $_.ExecutablePath.StartsWith($versionDir+'\',[StringComparison]::OrdinalIgnoreCase)}
    if($running){throw 'FX Journal is still running. Use Start > Stop Journal, wait and retry.'}
}
try {
    Write-Host 'FX Journal 7.1.11 - Trading Command Workspace'
    if(!(Test-Path -LiteralPath $python -PathType Leaf)){throw 'Installed Hybrid 7.1.11 not found.'}
    CheckStopped
    if($Mode -eq 'Restore'){
        & $python $update restore $versionDir $state
        if($LASTEXITCODE -ne 0){throw 'Restore failed. Preserve the backup and contact support.'}
        exit 0
    }
    & $python $update check $versionDir $state
    if($LASTEXITCODE -ne 0){throw 'Integrity check failed. No changes made.'}
    $cache=Join-Path $state 'native-7.1.1'
    $compiler=Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    $core=Join-Path $cache 'Microsoft.Web.WebView2.Core.dll'
    $forms=Join-Path $cache 'Microsoft.Web.WebView2.WinForms.dll'
    $loader=Join-Path $cache 'WebView2Loader.dll'
    foreach($f in @($compiler,$core,$forms,$loader)){if(!(Test-Path -LiteralPath $f -PathType Leaf)){throw 'Cached official WebView2 SDK or Windows compiler missing. Repair native mode first.'}}
    $sig=Get-AuthenticodeSignature -LiteralPath $loader
    if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'Microsoft Corporation'){throw 'WebView2 signature check failed.'}
    $tmp=Join-Path ([IO.Path]::GetTempPath()) ('fxj-workspace-check-'+[Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $tmp | Out-Null
    try {
        $src=Join-Path $PSScriptRoot 'payload\app\backend\native_shell\JournalHost.cs'
        $out=Join-Path $tmp 'JournalHost.exe'
        $refs=@('/reference:System.dll','/reference:System.Core.dll','/reference:System.Drawing.dll','/reference:System.Windows.Forms.dll','/reference:System.Web.Extensions.dll',"/reference:$core","/reference:$forms")
        & $compiler /nologo /target:winexe /platform:x64 /optimize+ "/out:$out" @refs $src
        if($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $out)){throw 'Native host preflight failed. No changes made.'}
        $test=Join-Path $tmp 'BrokerRegistryChecks.exe'
        & $compiler /nologo /target:exe /platform:x64 /optimize+ /main:BrokerRegistryChecks "/out:$test" @refs $src (Join-Path $PSScriptRoot 'BrokerRegistryChecks.cs')
        if($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $test)){throw 'Broker registry test compilation failed.'}
        Copy-Item -LiteralPath @($core,$forms,$loader) -Destination $tmp -Force
        & $test
        if($LASTEXITCODE -ne 0){throw 'Broker registry preflight failed.'}
    } finally {Remove-Item -LiteralPath $tmp -Recurse -Force}
    CheckStopped
    & $python $update install $versionDir $state
    if($LASTEXITCODE -ne 0){throw 'Update failed. Review the message above.'}
    Write-Host 'Open your normal desktop shortcut and select Trading Workspace.'
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
