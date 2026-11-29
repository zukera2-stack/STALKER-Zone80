param([Parameter(Mandatory=$true)][string]$Attempt)
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$ErrorActionPreference='Stop'
$root='D:\Zone80\Production\S04_03\WorkerV03R1'
$tb='D:\Zone80\P01_COPDEM_be0c722e9cd84473b9faa6e99cb66e8b\TB'
$exe=Join-Path $tb 'Editor\TerrainBuilder.exe'
$picker=Join-Path $Attempt 'Picker.exe'
$act=Join-Path $Attempt 'ACTION.txt'
$project=Join-Path $Attempt 'TBProject\S04_03.tv4p'
$wgc='D:\Zagruzka\ZPB_SHARED_TOOLS\windows-wgc-v1\capture_window.exe'
function Need($ok,$msg){if(!$ok){throw $msg}}
Need ((Split-Path (Split-Path $Attempt -Parent) -Parent) -eq $root -and (Split-Path $Attempt -Leaf) -match '^attempt-[0-9a-f]{32}$') 'attempt identity'
Need ((Get-FileHash $picker).Hash -eq '3D224BB98E67F9C4B6AD28C880944C2E5FE9E53D938B83BA0CF81F56DAB9FED9') 'picker identity'
Need ((Get-FileHash $exe).Hash -eq '69470C7FB029C5D63F849FDDB197DCE715ED219F7AE08BEC132472FF333A7AC7') 'stable TB identity'
Need ((Get-FileHash $project).Hash -eq 'E1D388E545E2AE679D9A988D725565480884ACAB6C09251FE6336FAEB674FC8C') 'project identity'
Need ((Get-FileHash $wgc).Hash -eq 'FB002B7D8EC4384176CF42302096162E78C1425E5BCCD6E486315C9FC8620F67') 'WGC identity'
function StopCheck {Need (!(Test-Path "$root\stop.request")) 'stop requested'}
StopCheck
Need (!(Get-Process -Name TerrainBuilder,TerrainBuilderNew -ErrorAction SilentlyContinue) -and !(Test-Path "$tb\ACTION.txt") -and !(Test-Path $act)) 'editor/action already present'
$r=@(& $picker launch-stable);$ec=$LASTEXITCODE
$r
Need ($ec -eq 0) 'launch failed'
$l=@($r|Where-Object {$_ -match '^LAUNCHED PID=\d+$'})
Need ($l.Count -eq 1) 'launch PID missing'
$editor=[int]($l[0].Substring(13))
Start-Sleep -Seconds 2
$p=Get-Process -Id $editor
Need ($p.Path -eq $exe -and $p.MainWindowTitle -eq 'Terrain Builder - unamedProject') 'new editor identity'
$ticks=$p.StartTime.ToUniversalTime().Ticks
$owner=[ordered]@{pid=$editor;ticks=$ticks;exe=$exe;project=$project}
[IO.File]::WriteAllText((Join-Path $Attempt 'owned-editor.json'),($owner|ConvertTo-Json -Compress),[Text.UTF8Encoding]::new($false))
function Inventory {
 StopCheck
 $r=@(& $picker uia-inventory $editor $ticks)
 $ec=$LASTEXITCODE
 Need ($ec -in @(0,4)) "inventory exit $ec"
 $l=@($r|Where-Object {$_ -like 'evidence=*'})
 Need ($l.Count -eq 1) 'inventory evidence'
 $dir=$l[0].Substring(9)
 Need ((Split-Path $dir -Parent) -eq $Attempt -and (Split-Path $dir -Leaf) -match '^[0-9a-f]{32}$') 'inventory evidence outside attempt'
 $script:log=Join-Path $dir 'CHILD.log'
 $script:lines=Get-Content $script:log -Encoding UTF8
 Need (@($lines|Where-Object {$_ -match '^nodes=\d+; UIAErrors=0;'}).Count -eq 1) 'UIA errors'
 $script:items=@($lines|Where-Object {$_ -like '{*'}|ForEach-Object {$_|ConvertFrom-Json})
 $script:inventoryExit=$ec
 "inventory exit=$ec log=$script:log"
}
function MatchControl($title,$name,$type,$pattern){
 $h=@($lines|Where-Object {$_ -match '^HWND=0x([0-9A-Fa-f]+);.*visible=True; enabled=True;.*title=' -and $_.EndsWith('title='+$title)})
 Need ($h.Count -eq 1) "not unique enabled window: $title"
 $hw=[Convert]::ToInt64(([regex]::Match($h[0],'^HWND=0x([0-9A-Fa-f]+)').Groups[1].Value),16)
 $m=@($items|Where-Object {$_.pid -eq $editor -and $_.hwnd -eq $hw -and $_.name -ceq $name -and $_.type -eq $type -and $_.enabled -and !$_.offscreen -and $_.patterns -contains $pattern})
 Need ($m.Count -eq 1) "not unique control: $title / $name"
 return $m[0]
}
function Act($title,$name,$type,$pattern,$operation,$value,$tag){
 StopCheck
 Need (!(Test-Path $act)) 'pending action'
 $m=MatchControl $title $name $type $pattern
 $archive=Join-Path $Attempt ($tag+'-action.txt')
 Need (!(Test-Path $archive)) 'already recorded action'
 [IO.File]::WriteAllLines($act,[string[]]@($title,$name,('@'+$m.id),$operation,$value),[Text.UTF8Encoding]::new($false))
 # If the picker times out, preserve the action and stop. No replay.
 $r=@(& $picker uia-inventory $editor $ticks)
 $ec=$LASTEXITCODE
 $r
 Need ($ec -in @(0,4)) "uncertain action $tag exit $ec; preserve"
 Move-Item -LiteralPath $act -Destination $archive
 Start-Sleep -Milliseconds 700
 Inventory
}
Inventory
Need ($inventoryExit -eq 0) 'fresh editor not ready'
Act 'Terrain Builder - unamedProject' 'Open project' 'ControlType.Button' 'InvokePatternIdentifiers.Pattern' 'invoke' '' 'open'
$field='Имя файла:'
$button='Открыть'
Act 'Open project...' $field 'ControlType.Edit' 'ValuePatternIdentifiers.Pattern' 'value' $project 'path'
$m=MatchControl 'Open project...' $field 'ControlType.Edit' 'ValuePatternIdentifiers.Pattern'
Need ($m.readable.value -ceq $project) 'filename readback mismatch'
Act 'Open project...' $button 'ControlType.Button' 'InvokePatternIdentifiers.Pattern' 'invoke' '' 'confirm'
# Native open may have a transient load dialog; inventory is read-only.
for($i=0;$inventoryExit -ne 0 -and $i -lt 4;$i++){Start-Sleep -Seconds 1;Inventory}
Need ($inventoryExit -eq 0) 'native load incomplete'
$p=Get-Process -Id $editor
Need ($p.Path -eq $exe -and $p.StartTime.ToUniversalTime().Ticks -eq $ticks -and $p.MainWindowTitle -eq 'Terrain Builder - S04_03' -and $p.Responding) 'opened editor identity'
foreach($n in @('height_tb.asc','satellite_tb_rgb.tif','Total object count: 0')){
 Need (@($items|Where-Object {$_.name -ceq $n -and $_.type -eq 'ControlType.Text' -and $_.pid -eq $editor}).Count -eq 1) "native layer/readback missing: $n"
}
Need (!($items|Where-Object {$_.type -eq 'ControlType.ListItem' -and $_.name -match 'ERROR|Colored and not colored bands'})) 'native console error'
Copy-Item -LiteralPath $log -Destination (Join-Path $Attempt 'reopen.log')
StopCheck
& $wgc $p.MainWindowHandle.ToInt64() $p.Id (Join-Path $Attempt 'reopen.png') $p.Path $p.StartTime.ToUniversalTime().ToFileTimeUtc() 'Terrain Builder - S04_03'
Need ($LASTEXITCODE -eq 0) 'WGC failed'
# No project mutation or Save. Close only the owned verified editor.
Need ($p.Path -eq $exe -and $p.StartTime.ToUniversalTime().Ticks -eq $ticks -and $p.MainWindowTitle -eq 'Terrain Builder - S04_03' -and !(Test-Path $act)) 'close identity'
Need ($p.CloseMainWindow()) 'graceful close refused'
Need ($p.WaitForExit(7000)) 'owned editor remains open; review'
[IO.File]::WriteAllText((Join-Path $Attempt 'native-result.json'),(@{status='REOPEN_PASS';pid=$editor;ticks=$ticks;closed=$true;layers=@('height_tb.asc','satellite_tb_rgb.tif');objects=0;visual='CAPTURED_NOT_ACCEPTED';mapframe='NOT_RUN'}|ConvertTo-Json -Compress),[Text.UTF8Encoding]::new($false))
'PASS native TB reopen and close; visual captured'
