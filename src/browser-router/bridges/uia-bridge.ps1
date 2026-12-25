# Windows UI Automation bridge for Hermes browser layer.
# Reaches NATIVE browser chrome that CDP cannot see: omnibox, tab strip,
# window controls, download shelf, permission/profile bubbles, print dialogs.
#
# Usage:
#   powershell -NoProfile -File uia-bridge.ps1 -Action list-windows
#   powershell -NoProfile -File uia-bridge.ps1 -Action dump -Window "Google Chrome"
#   powershell -NoProfile -File uia-bridge.ps1 -Action invoke -Window "Google Chrome" -Name "Reload"
#   powershell -NoProfile -File uia-bridge.ps1 -Action get-omnibox -Window "Google Chrome"
#
# SECURITY: read/invoke only. No credential entry, no wallet windows.
param(
  [Parameter(Mandatory=$true)][ValidateSet('list-windows','dump','invoke','get-omnibox','find')]
  [string]$Action,
  [string]$Window = '',
  [string]$Name = '',
  [string]$ControlType = '',
  [int]$MaxDepth = 4
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes

$AE   = [System.Windows.Automation.AutomationElement]
$Tree = [System.Windows.Automation.TreeScope]

# Wallet windows are never touched, per security policy.
$BLOCKED = @('MetaMask', 'Phantom', 'Magic Eden')

function Get-TopWindows {
  $root = $AE::RootElement
  $cond = New-Object System.Windows.Automation.PropertyCondition($AE::ClassNameProperty, 'Chrome_WidgetWin_1')
  $root.FindAll($Tree::Children, $cond)
}

function Resolve-Window([string]$match) {
  foreach ($w in Get-TopWindows) {
    $n = $w.Current.Name
    foreach ($b in $BLOCKED) {
      if ($n -like "*$b*") { throw "BLOCKED: window '$n' matches wallet policy denylist" }
    }
    if ([string]::IsNullOrEmpty($match) -or $n -like "*$match*") { return $w }
  }
  throw "No window matching '$match'"
}

function Dump-Element($el, $depth, $max) {
  if ($depth -gt $max) { return @() }
  $rows = @()
  $children = $el.FindAll($Tree::Children, [System.Windows.Automation.Condition]::TrueCondition)
  foreach ($c in $children) {
    try {
      $rows += [pscustomobject]@{
        depth       = $depth
        name        = $c.Current.Name
        controlType = $c.Current.ControlType.ProgrammaticName -replace 'ControlType\.', ''
        autoId      = $c.Current.AutomationId
        enabled     = $c.Current.IsEnabled
        patterns    = ($c.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName -replace 'PatternIdentifiers\.Pattern', '' }) -join ','
      }
      $rows += Dump-Element $c ($depth + 1) $max
    } catch {}
  }
  $rows
}

switch ($Action) {
  'list-windows' {
    $out = @()
    foreach ($w in Get-TopWindows) {
      $out += [pscustomobject]@{ name = $w.Current.Name; className = $w.Current.ClassName; nativeHandle = $w.Current.NativeWindowHandle }
    }
    $out | ConvertTo-Json -Depth 4
  }
  'dump' {
    $w = Resolve-Window $Window
    @{ window = $w.Current.Name; elements = (Dump-Element $w 0 $MaxDepth) } | ConvertTo-Json -Depth 8 -Compress
  }
  'get-omnibox' {
    $w = Resolve-Window $Window
    $cond = New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [System.Windows.Automation.ControlType]::Edit)
    $e = $w.FindFirst($Tree::Descendants, $cond)
    if (-not $e) { throw 'No omnibox found' }
    $vp = $e.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern)
    @{ name = $e.Current.Name; value = $vp.Current.Value; readOnly = $vp.Current.IsReadOnly } | ConvertTo-Json
  }
  'find' {
    $w = Resolve-Window $Window
    $rows = Dump-Element $w 0 $MaxDepth
    if ($Name)        { $rows = $rows | Where-Object { $_.name -like "*$Name*" } }
    if ($ControlType) { $rows = $rows | Where-Object { $_.controlType -eq $ControlType } }
    $rows | ConvertTo-Json -Depth 4
  }
  'invoke' {
    if (-not $Name) { throw '-Name is required for invoke' }
    $w = Resolve-Window $Window
    $cond = New-Object System.Windows.Automation.PropertyCondition($AE::NameProperty, $Name)
    $e = $w.FindFirst($Tree::Descendants, $cond)
    if (-not $e) { throw "No element named '$Name'" }
    $ip = $e.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
    $ip.Invoke()
    @{ invoked = $Name; window = $w.Current.Name } | ConvertTo-Json
  }
}
