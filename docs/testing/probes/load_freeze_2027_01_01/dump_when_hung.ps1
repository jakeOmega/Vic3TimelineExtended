# Waits for a Victoria 3 load to go silent after the game-rules line, then writes one small dump of it.
# Reads only: it never ends, pauses for long, or types into the game. Run it in Windows PowerShell before the launch:
#   powershell -ExecutionPolicy Bypass -File dump_when_hung.ps1 -Out C:\vic3te-data\load-freeze\plain_1.dmp
param([Parameter(Mandatory)][string]$Out, [int]$SilentS = 90, [int]$GiveUpMin = 25,
      [string]$Logs = (Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paradox Interactive\Victoria 3\logs'))
$ErrorActionPreference = 'Stop'
if (Test-Path $Out) { throw "$Out is there already" }
New-Item -ItemType Directory -Force (Split-Path $Out) | Out-Null
Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices; using Microsoft.Win32.SafeHandles;
public static class Dbg { [DllImport("dbghelp.dll", SetLastError=true)] public static extern bool MiniDumpWriteDump(
  IntPtr p, uint pid, SafeFileHandle f, uint type, IntPtr e, IntPtr u, IntPtr c); }
'@
function Tail($name) {
  $path = Join-Path $Logs $name
  # A log older than the game is the last session's: it would read as loaded.
  if (-not (Test-Path $path) -or (Get-Item $path).LastWriteTime -lt $p.StartTime) { return @{ size = -1; text = '' } }
  $fs = [IO.File]::Open($path, 'Open', 'Read', 'ReadWrite,Delete')
  try { $n = [Math]::Min(200000, $fs.Length); [void]$fs.Seek(-$n, 'End'); $b = New-Object byte[] $n
        [void]$fs.Read($b, 0, $n); return @{ size = $fs.Length; text = [Text.Encoding]::UTF8.GetString($b) } }
  finally { $fs.Close() }
}
$began = Get-Date; $end = $began.AddMinutes($GiveUpMin); $last = ''; $moved = $began
while ((Get-Date) -lt $end) {
  Start-Sleep 5
  $p = Get-Process victoria3 -ErrorAction SilentlyContinue | Where-Object { $_.StartTime -gt $began.AddSeconds(-5) } | Select-Object -First 1
  if (-not $p) { $moved = Get-Date; continue }
  $e = Tail 'error.log'; $d = Tail 'debug.log'
  $now = "$($p.Id) $($e.size) $($d.size)"
  if ($now -ne $last) { $last = $now; $moved = Get-Date; continue }
  if (($e.text + $d.text) -match 'is set but is never used') { "LOADED: it passed the point where it freezes"; exit 0 }
  if ($e.text -notmatch 'Duplicated key free_construction') { continue }
  if (((Get-Date) - $moved).TotalSeconds -lt $SilentS) { continue }
  # Which threads are busy: processor time over five seconds.
  $a = @{}; foreach ($t in $p.Threads) { try { $a[$t.Id] = $t.TotalProcessorTime.TotalSeconds } catch {} }
  Start-Sleep 5; $p.Refresh()
  $busy = foreach ($t in $p.Threads) { try { $s = $t.TotalProcessorTime.TotalSeconds - $a[$t.Id]; if ($s -gt 0.5) { "$($t.Id) $([Math]::Round($s / 5, 2))" } } catch {} }
  $busy | Set-Content ($Out + '.busy.txt')
  # A short-of-memory stall looks the same in the logs: free memory, and any desktop (dwm.exe) crash since the start.
  "free RAM GB: $([Math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB, 2))"
  $dwm = Get-WinEvent -FilterHashtable @{ LogName = 'Application'; StartTime = $began } -ErrorAction SilentlyContinue | Where-Object { $_.Message -match 'dwm\.exe' }
  "dwm.exe events: $(@($dwm).Count)"
  $f = [IO.File]::Create($Out)
  # Stacks, thread times and the memory the stacks point at (0x1 data segments, 0x40 indirect, 0x1000 thread info).
  $ok = [Dbg]::MiniDumpWriteDump($p.Handle, $p.Id, $f.SafeFileHandle, 0x1041, [IntPtr]::Zero, [IntPtr]::Zero, [IntPtr]::Zero)
  $code = [Runtime.InteropServices.Marshal]::GetLastWin32Error(); $f.Close()
  if (-not $ok) { "HUNG, but the dump failed: error $code"; exit 1 }
  "HUNG: dump of $((Get-Item $Out).Length) bytes, memory $([Math]::Round($p.PrivateMemorySize64 / 1GB, 2)) GB, busy threads (id, cores): $($busy -join '; ')"
  exit 0
}
"Gave up after $GiveUpMin minutes"; exit 2
