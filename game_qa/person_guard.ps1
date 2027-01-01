# Waits until a person uses the keyboard or mouse, then prints one line and exits 3. For a watcher beside a harness
# game on a computer someone may come back to: the harness types into the game itself, above all while `start` waits
# for the console, and Windows' input clock doesn't say whose input it was (docs/guides/python_tools.md).
#   powershell -ExecutionPolicy Bypass -File person_guard.ps1 [-StopFile PATH] [-MaxMinutes N]
#              [-LogFolder PATH [-StillMinutes N]]
# With LogFolder (the game's logs folder) it is also an alarm for a game that stands still: one line and exit 4 once
# none of the logs has changed size for StillMinutes. Not for a session left paused on purpose, whose logs are still.
# Exits 0 once StopFile exists or the minutes are up. It only reads, and stops nothing itself.
param([string]$StopFile = '', [double]$MaxMinutes = 720, [string]$LogFolder = '', [double]$StillMinutes = 20, [string]$SentFile = (Join-Path $env:TEMP 'te_qa_last_sent_input.json'))
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class TeQaInput {
    [StructLayout(LayoutKind.Sequential)] struct LASTINPUTINFO { public uint cbSize; public uint dwTime; }
    [DllImport("user32.dll")] static extern bool GetLastInputInfo(ref LASTINPUTINFO p);
    public static uint Last() {
        LASTINPUTINFO i = new LASTINPUTINFO(); i.cbSize = 8;
        if (!GetLastInputInfo(ref i)) throw new Exception("GetLastInputInfo failed");
        return i.dwTime;
    }
    // Ticks wrap every 49.7 days, so they are compared by their difference.
    public static int After(uint input, long sent) { return unchecked((int)(input - (uint)sent)); }
}
'@
$allowanceMs = 50      # win_helper.ALLOWANCE_MS
$confirmS = 4          # the helper notes its input once the request that sent it is done
function Ours([uint32]$at) {
    try { $file = Get-Content -Raw -ErrorAction Stop $SentFile | ConvertFrom-Json } catch { return $false }
    foreach ($w in $file.sent) {
        if ([TeQaInput]::After($at, $w[0]) -ge 0 -and [TeQaInput]::After($at, $w[1]) -le $allowanceMs) { return $true }
    }
    return $false
}
# The logs' sizes, read through an open file: a folder listing shows a log the game holds open at its old size.
function LogSizes {
    $sizes = foreach ($name in 'debug.log', 'error.log', 'dedicated_server.log') {
        try {
            $f = [IO.File]::Open((Join-Path $LogFolder $name), 'Open', 'Read', 'ReadWrite, Delete')
            try { $f.Length } finally { $f.Dispose() }
        } catch { 'none' }
    }
    return ($sizes -join ' ')
}
$sizes = ''
$movedAt = Get-Date
$lookAt = Get-Date
# Input before the guard began is nobody's business here.
$known = [TeQaInput]::Last()
$end = (Get-Date).AddMinutes($MaxMinutes)
while ((Get-Date) -lt $end) {
    if ($StopFile -and (Test-Path $StopFile)) { exit 0 }
    $input32 = [TeQaInput]::Last()
    if ($input32 -ne $known) {
        $at = Get-Date
        Start-Sleep -Seconds $confirmS
        if (-not (Ours $input32)) {
            "person: input at $($at.ToUniversalTime().ToString('HH:mm:ss')) UTC that the harness did not send"
            exit 3
        }
        $known = $input32
    }
    if ($LogFolder -and (Get-Date) -ge $lookAt) {
        $lookAt = (Get-Date).AddSeconds(15)
        $now = LogSizes
        if ($now -ne $sizes) { $sizes = $now; $movedAt = Get-Date }
        elseif (((Get-Date) - $movedAt).TotalMinutes -ge $StillMinutes) {
            "still: no game log has changed since $($movedAt.ToUniversalTime().ToString('HH:mm:ss')) UTC"
            exit 4
        }
    }
    Start-Sleep -Milliseconds 500
}
exit 0
