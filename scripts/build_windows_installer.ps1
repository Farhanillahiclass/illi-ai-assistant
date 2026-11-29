$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$buildRoot = Join-Path $repo "build\windows-installer"
$installerOutput = Join-Path $repo "dist\installer"
$buildEnvironment = Join-Path $repo ".installer-venv"
$buildPython = Join-Path $buildEnvironment "Scripts\python.exe"
$issFile = Join-Path $repo "installer\ILLI-AI.iss"
$reportFile = Join-Path $installerOutput "windows-installer-test-report.txt"
$script:passedChecks = 0
$script:cleanupFailed = $false
$script:testRoot = $null
$script:testIss = $null
$script:installDir = $null
$script:oldIliHome = $env:ILLI_HOME
$script:oldNoBrowser = $env:ILLI_NO_BROWSER
$script:oldPythonPath = $env:PYTHONPATH
$script:oldPythonHome = $env:PYTHONHOME
$script:oldPipVersionCheck = $env:PIP_DISABLE_PIP_VERSION_CHECK
$script:oldPipConfigFile = $env:PIP_CONFIG_FILE
$script:oldPipIndexUrl = $env:PIP_INDEX_URL
$script:oldPipExtraIndexUrl = $env:PIP_EXTRA_INDEX_URL
$script:oldPipFindLinks = $env:PIP_FIND_LINKS
$script:oldPipNoIndex = $env:PIP_NO_INDEX
$script:oldLocation = Get-Location
$script:buildSucceeded = $false

function Write-Pass {
    param([string]$Message)

    $script:passedChecks++
    Write-Host "PASS: $Message" -ForegroundColor Green
    Add-Content -LiteralPath $reportFile -Value "PASS: $Message"
}

function Invoke-CheckedCommand {
    param(
        [Parameter(Mandatory = $true)][string]$Executable,
        [Parameter(Mandatory = $true)][string[]]$Arguments,
        [string]$WorkingDirectory = $repo
    )

    Push-Location $WorkingDirectory
    try {
        & $Executable @Arguments
        $commandExitCode = $LASTEXITCODE
        if ($commandExitCode -ne 0) {
            throw "Command failed with exit code $commandExitCode`: $Executable $($Arguments -join ' ')"
        }
    }
    finally {
        Pop-Location
    }
}

function Resolve-InnoCompiler {
    if ($env:ISCC_PATH -and (Test-Path -LiteralPath $env:ISCC_PATH -PathType Leaf)) {
        return (Resolve-Path -LiteralPath $env:ISCC_PATH).Path
    }

    $command = Get-Command "ISCC.exe" -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }

    $candidates = @(
        (Join-Path $env:ProgramFiles "Inno Setup 7\ISCC.exe"),
        (Join-Path ${env:ProgramFiles(x86)} "Inno Setup 7\ISCC.exe"),
        (Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 7\ISCC.exe"),
        (Join-Path $env:ProgramFiles "Inno Setup 6\ISCC.exe"),
        (Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe"),
        (Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 6\ISCC.exe")
    )
    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate -PathType Leaf)) {
            return $candidate
        }
    }

    throw "Inno Setup 6 or 7 was not found. Install it from https://jrsoftware.org/isinfo.php or set ISCC_PATH to ISCC.exe."
}

function Get-DashboardOwnerProcess {
    $connection = Get-NetTCPConnection -LocalPort 5000 -State Listen -ErrorAction SilentlyContinue |
        Where-Object { $_.LocalAddress -eq "127.0.0.1" } |
        Select-Object -First 1
    if (-not $connection) {
        return $null
    }

    return Get-CimInstance Win32_Process -Filter ("ProcessId=" + $connection.OwningProcess) -ErrorAction SilentlyContinue
}

function Test-ShortcutLaunch {
    param(
        [string]$ShortcutPath,
        [string]$ExecutablePath,
        [string]$Label
    )

    if (-not (Test-Path -LiteralPath $ShortcutPath -PathType Leaf)) {
        throw "$Label shortcut was not installed: $ShortcutPath"
    }

    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut($ShortcutPath)
    if (-not [string]::Equals([IO.Path]::GetFullPath($shortcut.TargetPath), [IO.Path]::GetFullPath($ExecutablePath), [StringComparison]::OrdinalIgnoreCase)) {
        throw "$Label shortcut points to an unexpected executable."
    }
    if ($shortcut.Arguments) {
        throw "$Label shortcut contains unexpected arguments: $($shortcut.Arguments)"
    }
    if (-not [string]::Equals([IO.Path]::GetFullPath($shortcut.WorkingDirectory), [IO.Path]::GetFullPath($script:installDir), [StringComparison]::OrdinalIgnoreCase)) {
        throw "$Label shortcut has an incorrect working directory."
    }

    $serverStarted = $false
    $applicationStarted = $false
    $startedProcessId = $null
    $verifiedProcessId = $null
    try {
        $startedProcess = Start-Process -FilePath $ShortcutPath -PassThru
        $startedProcessId = [int]$startedProcess.Id
        $deadline = (Get-Date).AddSeconds(30)
        while ((Get-Date) -lt $deadline) {
            try {
                $dashboard = Invoke-WebRequest -Uri "http://127.0.0.1:5000/" -TimeoutSec 2 -UseBasicParsing
                $styles = Invoke-WebRequest -Uri "http://127.0.0.1:5000/styles.css" -TimeoutSec 2 -UseBasicParsing
                $applicationScript = Invoke-WebRequest -Uri "http://127.0.0.1:5000/app.js" -TimeoutSec 2 -UseBasicParsing
                $status = Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/status" -TimeoutSec 2
                $knowledge = Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/knowledge" -TimeoutSec 2
                $founder = Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/founder" -TimeoutSec 2
                $settings = Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/settings" -TimeoutSec 2
                if ($dashboard.StatusCode -eq 200 -and $dashboard.Content -match "ILLI AI" -and $styles.StatusCode -eq 200 -and $styles.Content.Length -gt 0 -and $applicationScript.StatusCode -eq 200 -and $applicationScript.Content.Length -gt 0 -and $status.name -eq "ILLI AI" -and $status.version -eq "1.2.6" -and $knowledge.count -gt 0 -and $founder.name -eq "Muhammad Farhan" -and $null -ne $settings) {
                    $serverStarted = $true
                    break
                }
            }
            catch {
                Start-Sleep -Milliseconds 500
            }
        }

        if (-not $serverStarted) {
            throw "$Label shortcut did not serve the expected ILLI AI status, settings, and bundled resources."
        }

        $applicationStarted = $true
        $dashboardProcess = Get-DashboardOwnerProcess
        if ($dashboardProcess -and $dashboardProcess.Name -eq "illi-ai.exe") {
            $verifiedProcessId = [int]$dashboardProcess.ProcessId
        }
        if (-not $verifiedProcessId -and $startedProcessId) {
            $startedProcessInfo = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $startedProcessId) -ErrorAction SilentlyContinue
            if ($startedProcessInfo.Name -eq "illi-ai.exe") {
                $verifiedProcessId = $startedProcessId
            }
        }
        if (-not $verifiedProcessId) {
            throw "$Label shortcut served the dashboard, but its ILLI AI process could not be verified (launched PID: $startedProcessId)."
        }
    }
    finally {
        $processIdsToStop = @()
        if ($verifiedProcessId) {
            $processIdsToStop += $verifiedProcessId
        }
        if ($startedProcessId) {
            $startedProcessInfo = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $startedProcessId) -ErrorAction SilentlyContinue
            if ($startedProcessInfo.Name -eq "illi-ai.exe" -and $processIdsToStop -notcontains $startedProcessId) {
                $processIdsToStop += $startedProcessId
            }
        }
        $dashboardProcess = Get-DashboardOwnerProcess
        if ($dashboardProcess -and $dashboardProcess.Name -eq "illi-ai.exe" -and $processIdsToStop -notcontains [int]$dashboardProcess.ProcessId) {
            $processIdsToStop += [int]$dashboardProcess.ProcessId
        }
        foreach ($processId in $processIdsToStop) {
            $process = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $processId) -ErrorAction SilentlyContinue
            if ($process.Name -eq "illi-ai.exe") {
                Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
            }
        }
        if ($applicationStarted) {
            $stopDeadline = (Get-Date).AddSeconds(15)
            do {
                $remainingIds = @()
                foreach ($processId in $processIdsToStop) {
                    $process = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $processId) -ErrorAction SilentlyContinue
                    if ($process.Name -eq "illi-ai.exe") {
                        $remainingIds += $processId
                    }
                }
                if ($remainingIds.Count -eq 0) {
                    break
                }
                Start-Sleep -Milliseconds 250
            } while ((Get-Date) -lt $stopDeadline)
            if ($remainingIds.Count -gt 0) {
                throw "$Label test application process did not stop cleanly."
            }
            Start-Sleep -Milliseconds 500
        }
    }

    Write-Pass "$Label shortcut launches the installed application and serves packaged resources"
}

function Invoke-TestInstall {
    param(
        [string]$SetupPath,
        [string]$InstallDirectory,
        [string]$GroupName
    )

    $arguments = '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP- /DIR="' + $InstallDirectory + '" /GROUP="' + $GroupName + '" /TASKS=desktopicon'
    $process = Start-Process -FilePath $SetupPath -ArgumentList $arguments -Wait -PassThru
    if ($process.ExitCode -ne 0) {
        throw "The installer exited with code $($process.ExitCode)."
    }
}

function Invoke-TestUninstall {
    param([string]$InstallDirectory)

    $uninstaller = Join-Path $InstallDirectory "unins000.exe"
    if (-not (Test-Path -LiteralPath $uninstaller -PathType Leaf)) {
        throw "The installed uninstaller was not found: $uninstaller"
    }

    $logPath = Join-Path (Split-Path -Parent $InstallDirectory) ("uninstall-" + [Guid]::NewGuid().ToString("N") + ".log")
    $process = Start-Process -FilePath $uninstaller -ArgumentList ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG="' + $logPath + '"') -Wait -PassThru
    if ($process.ExitCode -ne 0) {
        throw "The uninstaller exited with code $($process.ExitCode)."
    }

    $deadline = (Get-Date).AddSeconds(15)
    do {
        $remainingEntries = @()
        if (Test-Path -LiteralPath $InstallDirectory) {
            $remainingEntries = @(Get-ChildItem -LiteralPath $InstallDirectory -Force -Recurse -ErrorAction Stop)
        }
        if ($remainingEntries.Count -eq 0) {
            break
        }
        Start-Sleep -Milliseconds 250
    } while ((Get-Date) -lt $deadline)
    if ($remainingEntries.Count -gt 0) {
        throw "Uninstall left application files in '$InstallDirectory'. See the isolated diagnostic log: $logPath"
    }
    if (Test-Path -LiteralPath $InstallDirectory) {
        Remove-Item -LiteralPath $InstallDirectory -Force
    }
    if (Test-Path -LiteralPath $InstallDirectory) {
        throw "Uninstall left the isolated installation directory: $InstallDirectory"
    }
}

$exitCode = 1
try {
    if (-not [Environment]::Is64BitOperatingSystem) {
        throw "The current build supports x64 Windows only."
    }

    $iscc = Resolve-InnoCompiler
    $pythonCommand = Get-Command "python.exe" -ErrorAction Stop
    $basePython = $pythonCommand.Source
    $pythonVersion = & $basePython -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
    if ($LASTEXITCODE -ne 0 -or $pythonVersion.Trim() -notin @("3.10", "3.11", "3.12")) {
        throw "Python 3.10, 3.11, or 3.12 is required to build the installer; found '$($pythonVersion.Trim())'."
    }

    New-Item -ItemType Directory -Path $buildRoot -Force | Out-Null
    New-Item -ItemType Directory -Path $installerOutput -Force | Out-Null
    Set-Content -LiteralPath $reportFile -Value "ILLI AI Windows installer build and test report"
    Add-Content -LiteralPath $reportFile -Value "Python: $($pythonVersion.Trim()); Windows: $([Environment]::OSVersion.Version); architecture: x64"
    Write-Host "Using Inno Setup compiler: $iscc"
    Write-Host "Using Python: $basePython ($($pythonVersion.Trim()))"

    $env:PYTHONPATH = $null
    $env:PYTHONHOME = $null
    $env:PIP_DISABLE_PIP_VERSION_CHECK = "1"
    $pipConfig = Join-Path $buildRoot "pip-empty.ini"
    Set-Content -LiteralPath $pipConfig -Value ""
    $env:PIP_CONFIG_FILE = $pipConfig
    $env:PIP_INDEX_URL = "https://pypi.org/simple"
    $env:PIP_EXTRA_INDEX_URL = $null
    $env:PIP_FIND_LINKS = $null
    $env:PIP_NO_INDEX = $null

    if (-not (Test-Path -LiteralPath $buildPython -PathType Leaf)) {
        Invoke-CheckedCommand -Executable $basePython -Arguments @("-m", "venv", $buildEnvironment)
    }
    Invoke-CheckedCommand -Executable $buildPython -Arguments @("-m", "pip", "install", "--upgrade", "pip")
    Invoke-CheckedCommand -Executable $buildPython -Arguments @("-m", "pip", "install", ".[installer,test]")
    Write-Pass "Isolated installer build environment and PyInstaller dependencies"

    $script:testRoot = Join-Path $env:TEMP ("illi-ai-installer-test-" + [Guid]::NewGuid().ToString("N"))
    $projectTestData = Join-Path $script:testRoot "project-test-data"
    New-Item -ItemType Directory -Path $projectTestData -Force | Out-Null
    $env:ILLI_HOME = $projectTestData
    $env:ILLI_NO_BROWSER = "1"
    Invoke-CheckedCommand -Executable $buildPython -Arguments @("-m", "compileall", "-q", "src", "scripts", "tests", "app.py", "main.py") -WorkingDirectory $repo
    Write-Pass "Python compile checks"
    $pytestTemp = Join-Path $script:testRoot "pytest-temp"
    Invoke-CheckedCommand -Executable $buildPython -Arguments @("-m", "pytest", "-q", "--basetemp", $pytestTemp) -WorkingDirectory $repo
    Write-Pass "Project unit and Windows integration tests"

    $frozenOutput = Join-Path $buildRoot "pyinstaller-dist"
    $pyinstallerWork = Join-Path $buildRoot "pyinstaller-work"
    $pyinstallerSpec = Join-Path $buildRoot "spec"
    $dashboardData = (Join-Path $repo "src\illi_ai\dashboard") + ";illi_ai\dashboard"
    $resourceData = (Join-Path $repo "src\illi_ai\resources") + ";illi_ai\resources"
    $pyinstallerArguments = @(
        "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onedir", "--console",
        "--name", "illi-ai",
        "--icon", (Join-Path $repo "src\illi_ai\resources\illi.ico"),
        "--add-data", $dashboardData,
        "--add-data", $resourceData,
        "--collect-all", "cv2",
        "--distpath", $frozenOutput,
        "--workpath", $pyinstallerWork,
        "--specpath", $pyinstallerSpec,
        (Join-Path $repo "scripts\windows_frozen_launcher.py")
    )
    Invoke-CheckedCommand -Executable $buildPython -Arguments $pyinstallerArguments -WorkingDirectory $repo

    $applicationDirectory = Join-Path $frozenOutput "illi-ai"
    $applicationExecutable = Join-Path $applicationDirectory "illi-ai.exe"
    if (-not (Test-Path -LiteralPath $applicationExecutable -PathType Leaf)) {
        throw "PyInstaller completed without producing $applicationExecutable."
    }
    if (-not (Test-Path -LiteralPath (Join-Path $applicationDirectory "_internal\illi_ai\dashboard\index.html") -PathType Leaf)) {
        throw "The frozen application is missing the dashboard HTML."
    }
    if (-not (Test-Path -LiteralPath (Join-Path $applicationDirectory "_internal\illi_ai\resources\illi.ico") -PathType Leaf)) {
        throw "The frozen application is missing the ILLI icon."
    }
    Write-Pass "PyInstaller includes the launcher, dashboard, icon, and bundled resources"

    $productionArguments = @(
        "/O$installerOutput",
        "/FILLI-AI-Setup-1.2.6",
        $issFile
    )
    Invoke-CheckedCommand -Executable $iscc -Arguments $productionArguments -WorkingDirectory $repo
    $productionSetup = Join-Path $installerOutput "ILLI-AI-Setup-1.2.6.exe"
    if (-not (Test-Path -LiteralPath $productionSetup -PathType Leaf)) {
        throw "Inno Setup did not produce the production installer."
    }
    $setupInfo = Get-Item -LiteralPath $productionSetup
    if ($setupInfo.Length -lt 1000000) {
        throw "The installer file is unexpectedly small ($($setupInfo.Length) bytes)."
    }
    Write-Pass "Inno Setup produced the branded version 1.2.6 installer ($($setupInfo.Length) bytes)"

    $script:installDir = Join-Path $script:testRoot "installed app"
    $testOutput = Join-Path $script:testRoot "test-setup"
    $testDesktop = Join-Path $script:testRoot "isolated desktop"
    $testStartMenu = Join-Path $script:testRoot "isolated start menu"
    $testGroup = "ILLI AI Installer Test " + [Guid]::NewGuid().ToString("N")
    $testData = Join-Path $script:testRoot "user data"
    New-Item -ItemType Directory -Path $testOutput,$testDesktop,$testStartMenu,$testData -Force | Out-Null
    $script:testIss = Join-Path (Join-Path $repo "installer") ("ILLI-AI-test-" + [Guid]::NewGuid().ToString("N") + ".iss")
    $escapedTestDesktop = $testDesktop.Replace('"', '""')
    $escapedTestStartMenu = $testStartMenu.Replace('"', '""')
    $escapedIssPath = $issFile.Replace('"', '""')
    $testScript = "#define InstallerTest`r`n#define TestDesktopDir `"$escapedTestDesktop`"`r`n#define TestStartMenuDir `"$escapedTestStartMenu`"`r`n#include `"$escapedIssPath`"`r`n"
    [IO.File]::WriteAllText($script:testIss, $testScript, (New-Object Text.UTF8Encoding($false)))

    $testCompileArguments = @(
        "/O$testOutput",
        "/FILLI-AI-Setup-Test-1.2.6",
        $script:testIss
    )
    Invoke-CheckedCommand -Executable $iscc -Arguments $testCompileArguments -WorkingDirectory $repo
    $testSetup = Join-Path $testOutput "ILLI-AI-Setup-Test-1.2.6.exe"
    if (-not (Test-Path -LiteralPath $testSetup -PathType Leaf)) {
        throw "Inno Setup did not produce the isolated integration-test installer."
    }

    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 5000)
    $listenerStarted = $false
    try {
        $listener.Start()
        $listenerStarted = $true
    }
    catch {
        throw "Port 5000 is already in use. Stop that service and rerun the installer test; no existing process was changed."
    }
    finally {
        if ($listenerStarted) {
            $listener.Stop()
        }
    }

    $env:ILLI_HOME = $testData
    $env:ILLI_NO_BROWSER = "1"
    Set-Location $script:testRoot
    $script:installed = $false

    Invoke-TestInstall -SetupPath $testSetup -InstallDirectory $script:installDir -GroupName $testGroup
    $script:installed = $true
    $installedExecutable = Join-Path $script:installDir "illi-ai.exe"
    $startMenuLink = Join-Path $testStartMenu "ILLI AI.lnk"
    $desktopLink = Join-Path $testDesktop "ILLI AI.lnk"
    if (-not (Test-Path -LiteralPath $installedExecutable -PathType Leaf)) {
        throw "Fresh installation did not install the application executable."
    }
    if (-not (Test-Path -LiteralPath (Join-Path $script:installDir "_internal\illi_ai\resources\founder.json") -PathType Leaf)) {
        throw "Installed application is missing its bundled author configuration."
    }
    Invoke-CheckedCommand -Executable $installedExecutable -Arguments @("--help") -WorkingDirectory $script:testRoot
    Write-Pass "Fresh installation works outside the source checkout and the packaged CLI starts"

    Test-ShortcutLaunch -ShortcutPath $startMenuLink -ExecutablePath $installedExecutable -Label "Start Menu"
    Test-ShortcutLaunch -ShortcutPath $desktopLink -ExecutablePath $installedExecutable -Label "Desktop"

    $sentinel = Join-Path $testData "installer-user-data-sentinel.txt"
    Set-Content -LiteralPath $sentinel -Value "preserve user data"
    Invoke-TestUninstall -InstallDirectory $script:installDir
    $script:installed = $false
    if (Test-Path -LiteralPath $script:installDir) {
        throw "Uninstall did not remove the test application directory."
    }
    if ((Test-Path -LiteralPath $startMenuLink) -or (Test-Path -LiteralPath $desktopLink)) {
        throw "Uninstall did not remove installer-created shortcuts."
    }
    if (-not (Test-Path -LiteralPath $sentinel -PathType Leaf)) {
        throw "Uninstall removed the isolated user-data sentinel."
    }
    Write-Pass "Uninstaller removes application files and both shortcuts while preserving user data"

    Invoke-TestInstall -SetupPath $testSetup -InstallDirectory $script:installDir -GroupName $testGroup
    $script:installed = $true
    if (-not (Test-Path -LiteralPath $startMenuLink -PathType Leaf) -or -not (Test-Path -LiteralPath $desktopLink -PathType Leaf)) {
        throw "Reinstallation did not recreate both shortcuts."
    }
    Test-ShortcutLaunch -ShortcutPath $startMenuLink -ExecutablePath $installedExecutable -Label "Reinstalled Start Menu"
    Invoke-TestUninstall -InstallDirectory $script:installDir
    $script:installed = $false
    if (-not (Test-Path -LiteralPath $sentinel -PathType Leaf)) {
        throw "Reinstall/uninstall cycle removed user data."
    }
    Write-Pass "Clean reinstall and second uninstall preserve the same user data"

    $pypiEnvironment = Join-Path $script:testRoot "pypi-compatibility"
    $pypiPython = Join-Path $pypiEnvironment "Scripts\python.exe"
    Invoke-CheckedCommand -Executable $basePython -Arguments @("-m", "venv", $pypiEnvironment) -WorkingDirectory $script:testRoot
    Invoke-CheckedCommand -Executable $pypiPython -Arguments @("-m", "pip", "install", "illi-ai-professional==1.2.6") -WorkingDirectory $script:testRoot
    $env:ILLI_HOME = Join-Path $script:testRoot "pypi-data"
    Invoke-CheckedCommand -Executable $pypiPython -Arguments @("-c", "from importlib.metadata import version; from illi_ai.app import app; assert version('illi-ai-professional') == '1.2.6'; assert app.test_client().get('/').status_code == 200") -WorkingDirectory $script:testRoot
    Invoke-CheckedCommand -Executable $pypiPython -Arguments @("-m", "illi_ai", "--help") -WorkingDirectory $script:testRoot
    Invoke-CheckedCommand -Executable (Join-Path $pypiEnvironment "Scripts\illi-ai.exe") -Arguments @("--help") -WorkingDirectory $script:testRoot
    Invoke-CheckedCommand -Executable $pypiPython -Arguments @("-m", "pip", "check") -WorkingDirectory $script:testRoot
    Write-Pass "Published PyPI 1.2.6 installs, imports, launches, and remains dependency-consistent"

    $script:buildSucceeded = $true
    $exitCode = 0
    Add-Content -LiteralPath $reportFile -Value "Result: $($script:passedChecks) checks passed."
    Write-Host "`nInstaller build and local validation complete: $($script:passedChecks) checks passed." -ForegroundColor Green
    Write-Host "Installer: $productionSetup"
    Write-Host ("Size: {0:N1} MB" -f ($setupInfo.Length / 1MB))
    Write-Host "Test report: $reportFile"
}
catch {
    $message = $_.Exception.Message
    Write-Host "FAIL: $message" -ForegroundColor Red
    if (Test-Path -LiteralPath $reportFile) {
        Add-Content -LiteralPath $reportFile -Value "FAIL: $message"
    }
    $exitCode = 1
}
finally {
    if ($script:testIss -and (Test-Path -LiteralPath $script:testIss -PathType Leaf)) {
        Remove-Item -LiteralPath $script:testIss -Force
    }

    if ($script:installed -and $script:installDir) {
        try {
            Invoke-TestUninstall -InstallDirectory $script:installDir
            $script:installed = $false
        }
        catch {
            Write-Warning "Could not automatically remove the isolated test install. Inspect: $script:installDir"
            $script:cleanupFailed = $true
        }
    }

    Set-Location $script:oldLocation
    $env:ILLI_HOME = $script:oldIliHome
    $env:ILLI_NO_BROWSER = $script:oldNoBrowser
    $env:PYTHONPATH = $script:oldPythonPath
    $env:PYTHONHOME = $script:oldPythonHome
    $env:PIP_DISABLE_PIP_VERSION_CHECK = $script:oldPipVersionCheck
    $env:PIP_CONFIG_FILE = $script:oldPipConfigFile
    $env:PIP_INDEX_URL = $script:oldPipIndexUrl
    $env:PIP_EXTRA_INDEX_URL = $script:oldPipExtraIndexUrl
    $env:PIP_FIND_LINKS = $script:oldPipFindLinks
    $env:PIP_NO_INDEX = $script:oldPipNoIndex

    if ($script:buildSucceeded -and $script:testRoot -and (Test-Path -LiteralPath $script:testRoot)) {
        Remove-Item -LiteralPath $script:testRoot -Recurse -Force
    }
    if ($script:buildSucceeded -and (Test-Path -LiteralPath $buildRoot)) {
        Remove-Item -LiteralPath $buildRoot -Recurse -Force
    }
}

if ($script:cleanupFailed) {
    $exitCode = 1
}
exit $exitCode
