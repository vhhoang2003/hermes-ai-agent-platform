# Resource benchmark for the Hermes browser execution layer.
# Measures RSS + process counts for each tier, so lazy-init claims are backed by numbers.
param([switch]$Json)

function Get-Stats([string]$namePattern, [string]$label) {
  $procs = Get-Process -Name $namePattern -ErrorAction SilentlyContinue
  if (-not $procs) { return [pscustomobject]@{ layer = $label; processes = 0; rssMB = 0; privateMB = 0 } }
  [pscustomobject]@{
    layer     = $label
    processes = @($procs).Count
    rssMB     = [math]::Round((($procs | Measure-Object WorkingSet64 -Sum).Sum / 1MB), 1)
    privateMB = [math]::Round((($procs | Measure-Object PrivateMemorySize64 -Sum).Sum / 1MB), 1)
  }
}

# Chrome launched by chrome-devtools-mcp uses the dedicated profile; separate it
# from the user's own Chrome by inspecting the command line.
$allChrome = Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" -ErrorAction SilentlyContinue
$autoPids = @($allChrome | Where-Object { $_.CommandLine -like '*hermes*browser*hermes-chrome-profile*' } | ForEach-Object { $_.ProcessId })
$userPids = @($allChrome | Where-Object { $_.CommandLine -notlike '*hermes*browser*hermes-chrome-profile*' } | ForEach-Object { $_.ProcessId })

$allNode = Get-CimInstance Win32_Process -Filter "Name='node.exe'" -ErrorAction SilentlyContinue
# Only node processes that ARE our browser layer. OmniRoute's own node server is
# pre-existing infrastructure and must not be charged to this layer.
$mcpPids = @($allNode | Where-Object { $_.CommandLine -like '*chrome-devtools-mcp*' } | ForEach-Object { $_.ProcessId })
$pwPids  = @($allNode | Where-Object { $_.CommandLine -like '*playwright*' } | ForEach-Object { $_.ProcessId })
$omniPids = @($allNode | Where-Object { $_.CommandLine -like '*omniroute*' } | ForEach-Object { $_.ProcessId })

function Sum-Pids($pids, $label) {
  if (-not $pids -or $pids.Count -eq 0) { return [pscustomobject]@{ layer = $label; processes = 0; rssMB = 0; privateMB = 0 } }
  $p = Get-Process -Id $pids -ErrorAction SilentlyContinue
  [pscustomobject]@{
    layer     = $label
    processes = @($p).Count
    rssMB     = [math]::Round((($p | Measure-Object WorkingSet64 -Sum).Sum / 1MB), 1)
    privateMB = [math]::Round((($p | Measure-Object PrivateMemorySize64 -Sum).Sum / 1MB), 1)
  }
}

$rows = @(
  (Sum-Pids $autoPids 'chrome (hermes automation profile)'),
  (Sum-Pids $mcpPids  'node: chrome-devtools-mcp server'),
  (Sum-Pids $pwPids   'node: playwright driver'),
  (Sum-Pids $userPids 'chrome (user profiles - NOT ours)'),
  (Sum-Pids $omniPids 'node: OmniRoute (pre-existing - NOT ours)')
)

$ours = @($rows[0], $rows[1], $rows[2])
$total = [pscustomobject]@{
  layer     = 'TOTAL attributable to Hermes browser layer'
  processes = ($ours | Measure-Object processes -Sum).Sum
  rssMB     = [math]::Round((($ours | Measure-Object rssMB -Sum).Sum), 1)
  privateMB = [math]::Round((($ours | Measure-Object privateMB -Sum).Sum), 1)
}
$rows += $total

if ($Json) { $rows | ConvertTo-Json -Depth 4 } else { $rows | Format-Table -AutoSize }
