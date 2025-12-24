param(
    [string]$SQLServerInstance = "$env:COMPUTERNAME\SQLEXPRESS",
    [string]$DatabaseName = "F1_Tickets4U",
    [string]$SQLScriptsPath = (Join-Path -Path $PSScriptRoot -ChildPath "sql files")
)

$ScriptRoot = $PSScriptRoot
$timestampForFile = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$logFileName = "setup_log_$timestampForFile.txt"
$LogFile = Join-Path -Path $ScriptRoot -ChildPath $logFileName

function Write-Log {
    param(
        [string]$Message,
        [string]$Level = "INFO"
    )
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $LogMessage = "[$Timestamp] [$Level] - $Message"
    Add-Content -Path $LogFile -Value $LogMessage
    switch ($Level) {
        "INFO"  { Write-Host $LogMessage -ForegroundColor Green }
        "WARN"  { Write-Host $LogMessage -ForegroundColor Yellow }
        "ERROR" { Write-Host $LogMessage -ForegroundColor Red }
    }
}

Try {
    Write-Log -Message "===== Script started with the following settings ====="
    Write-Log -Message "Log file for this run: $LogFile"
    Write-Log -Message "SQL Server Instance: $SQLServerInstance"
    Write-Log -Message "Database Name: $DatabaseName"
    Write-Log -Message "Path to SQL Scripts: $SQLScriptsPath"
    
    Write-Log -Message "Checking PowerShell version..."
    if ($PSVersionTable.PSVersion.Major -lt 7) {
        throw "This script requires PowerShell version 7.0 or higher. You are running version $($PSVersionTable.PSVersion). Script aborted."
    }
    Write-Log -Message "PowerShell version $($PSVersionTable.PSVersion) is compatible."

    if (-not (Test-Path -Path $SQLScriptsPath -PathType Container)) {
        throw "The specified SQL scripts folder was not found at '$SQLScriptsPath'."
    }
    Write-Log -Message "Parameter 'SQLScriptsPath' is a valid folder."

    $serviceInstanceName = if ($SQLServerInstance -like "*\*") { $SQLServerInstance.Split('\')[1] } else { "MSSQLSERVER" }
    $service = Get-Service -Name "MSSQL`$$serviceInstanceName" -ErrorAction SilentlyContinue
    if ($service -and $service.Status -eq 'Running') {
        Write-Log -Message "SQL Server service '$($service.Name)' is running."
    } else {
        throw "Cannot find or connect to the SQL Server service. Please ensure it is installed and running."
    }

    Write-Log -Message "Querying SQL Server version..."
    $versionQuery = "sqlcmd -S `"$SQLServerInstance`" -d `"master`" -Q `"SET NOCOUNT ON; SELECT @@VERSION`""
    $sqlVersionResult = Invoke-Expression $versionQuery
    if ($sqlVersionResult) {
        $formattedVersion = $sqlVersion_Result -join " "
        Write-Log -Message "Detected SQL Server version: $formattedVersion"
    } else {
        Write-Log -Message "Could not determine SQL Server version." -Level "WARN"
    }

    $sqlFileNames = @(
        "01_Create_Database.sql",
        "02_Create_Tables.sql",
        "03_Insert_GPs.sql"
    )
    Write-Log -Message "Starting execution of a predefined list of $($sqlFileNames.Count) SQL script(s)..."

    foreach ($fileName in $sqlFileNames) {
        $filePath = Join-Path -Path $SQLScriptsPath -ChildPath $fileName
        if (-not (Test-Path -Path $filePath)) {
            throw "The required script file '$fileName' was not found in '$SQLScriptsPath'."
        }

        Write-Log -Message "Executing: $fileName"

        $connectionDatabase = $DatabaseName
        if ($fileName -eq "01_Create_Database.sql") {
            $connectionDatabase = "master"
        }

        $command = "sqlcmd -S `"$SQLServerInstance`" -d `"$connectionDatabase`" -i `"$filePath`""
        Invoke-Expression $command
        
        if ($LASTEXITCODE -ne 0) {
            throw "An error occurred while executing '$fileName'. Check the output above for details. Halting script."
        }
        
        Write-Log -Message "Successfully executed script '$fileName'."

        Write-Host " ==> Step '$fileName' completed successfully! <== " -ForegroundColor Black -BackgroundColor Green
        Write-Host ""
    }

    Write-Log -Message "All predefined scripts have been processed successfully."
}
Catch {
    Write-Log -Message "AN ERROR OCCURRED: $($_.Exception.Message)" -Level "ERROR"
}
Finally {
    Write-Log -Message "===== Script finished ====="
}

Read-Host -Prompt "Press Enter to exit"