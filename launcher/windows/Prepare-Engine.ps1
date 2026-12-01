# Preparation on a connected Windows 10/11 PC with system PowerShell 5.1+.
# No install on destination. Run only if your system policy permits scripts.
param([string]$Archive)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$root=$PSScriptRoot
$target=Join-Path $root 'engine'
if(Test-Path $target){throw 'engine already exists; use a new launcher folder'}
$bytes=[IO.File]::ReadAllBytes((Join-Path $root 'Local-WPS.exe'))
$pe=[BitConverter]::ToInt32($bytes,60)
$machine=[BitConverter]::ToUInt16($bytes,$pe+4)
if($machine -eq 0x14c){$name='DesktopEditors_x86.zip'}elseif($machine -eq 0x8664){$name='DesktopEditors_x64.zip'}else{throw 'Unsupported launcher architecture'}
$manifest=Get-Content (Join-Path $root 'upstream.lock.json') -Raw | ConvertFrom-Json
$asset=$manifest.assets | Where-Object {$_.name -eq $name}
if(!$asset){throw 'Missing locked vendor asset'}
$temp=Join-Path $root ('.prepare-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $temp | Out-Null
try{
    if(!$Archive){
        $Archive=Join-Path $temp $name
        Invoke-WebRequest -Uri $asset.url -OutFile $Archive -UseBasicParsing
    }
    if((Get-Item -LiteralPath $Archive).Length -ne $asset.size -or (Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash -ne $asset.sha256){throw 'Official package verification failed'}
    $stage=Join-Path $temp 'engine'
    Expand-Archive -LiteralPath $Archive -DestinationPath $stage
    if(!(Test-Path (Join-Path $stage 'DesktopEditors.exe'))){throw 'Invalid vendor ZIP layout'}
    Move-Item -LiteralPath $stage -Destination $target
    @{target=$name;tag=$manifest.tag;asset=$asset;source=$manifest.source} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $root 'upstream.json') -Encoding UTF8
    Write-Host 'Prepared. Copy this whole folder to the offline PC; start Local-WPS.exe.'
}finally{Remove-Item -LiteralPath $temp -Recurse -Force}
