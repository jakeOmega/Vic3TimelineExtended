# Waits until a person uses the keyboard or mouse, then prints one line and exits 3. For a watcher beside a harness
# game on a computer someone may come back to: the harness types into the game itself, above all while `start` waits
# for the console, and Windows' input clock doesn't say whose input it was (docs/guides/python_tools.md).
#   powershell -ExecutionPolicy Bypass -File person_guard.ps1 [-StopFile PATH] [-MaxMinutes N]
# Exits 0 once StopFile exists or the minutes are up. It only reads, and stops nothing itself.
param([string]$StopFile = '', [double]$MaxMinutes = 720, [string]$SentFile = (Join-Path $env:TEMP 'te_qa_last_sent_input.json'))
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
    Start-Sleep -Milliseconds 500
}
exit 0
