<#
.SYNOPSIS
  Credit-safe deployment of ATS Resume Analyzer backend to Azure Container Apps (Consumption Plan).
  Designed for Azure for Students ($100 credits):
    - Pulls from free public GHCR image (no $5/mo Azure Container Registry)
    - Disables Log Analytics Workspace (--logs-destination none) to prevent log ingestion charges
    - Scales to 0 replicas when idle (--min-replicas 0 --max-replicas 2)
    - Uses 1 vCPU / 2 GiB RAM (fits comfortably inside monthly free Container Apps grant)
#>

param(
    [string]$ResourceGroup = "rg-ats-resume-analyzer",
    [string]$Location = "centralindia",
    [string]$EnvName = "cae-ats-analyzer",
    [string]$AppName = "ats-resume-analyzer-api",
    [string]$Image = "ghcr.io/abdulrehman1610/ats-resume-analyzer-api:latest",
    [string]$FrontendUrl = "http://localhost:5173",
    [ValidateSet("", "groq", "gemini", "openai", "anthropic")]
    [string]$LlmProvider = "",
    [string]$LlmApiKey = ""
)

$ErrorActionPreference = "Stop"

Write-Host "==> Checking Azure CLI login..." -ForegroundColor Cyan
az account show --only-show-errors | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Error "Not logged in. Run 'az login' first and retry."
    exit 1
}

Write-Host "==> Ensuring containerapp CLI extension and resource providers..." -ForegroundColor Cyan
az extension add --name containerapp --upgrade --only-show-errors | Out-Null
az provider register --namespace Microsoft.App --wait --only-show-errors | Out-Null
az provider register --namespace Microsoft.OperationalInsights --only-show-errors | Out-Null

function Test-AzExists {
    param([scriptblock]$Command)
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        $out = & $Command 2>$null
        return ($LASTEXITCODE -eq 0 -and [bool]$out)
    } finally {
        $ErrorActionPreference = $prev
    }
}

function Invoke-AzChecked {
    param([scriptblock]$Command, [string]$ActionName)
    & $Command | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Error "$ActionName failed (exit code $LASTEXITCODE). If you saw RequestDisallowedByAzure, run: az policy assignment list --query `"[].parameters.listOfAllowedLocations.value[]`" -o tsv"
        exit $LASTEXITCODE
    }
}

Write-Host "==> Creating Resource Group '$ResourceGroup' in '$Location'..." -ForegroundColor Cyan
Invoke-AzChecked -ActionName "Resource group creation" -Command {
    az group create --name $ResourceGroup --location $Location --only-show-errors
}

Write-Host "==> Creating Container Apps Environment '$EnvName' (logs-destination=none to save credits)..." -ForegroundColor Cyan
$envExists = Test-AzExists { az containerapp env show --name $EnvName --resource-group $ResourceGroup --only-show-errors }
if (-not $envExists) {
    Invoke-AzChecked -ActionName "Container Apps Environment creation" -Command {
        az containerapp env create `
            --name $EnvName `
            --resource-group $ResourceGroup `
            --location $Location `
            --logs-destination none `
            --only-show-errors
    }
}

$envVars = @(
    "APP_ENV=production",
    "CORS_ORIGINS=$FrontendUrl",
    "MAX_UPLOAD_MB=5",
    "PRELOAD_EMBEDDING_MODEL=true",
    "HF_HUB_OFFLINE=1",
    "TRANSFORMERS_OFFLINE=1"
)

$secretArgs = @()
if ($LlmProvider -and $LlmApiKey) {
    $envVars += "LLM_PROVIDER=$LlmProvider"
    switch ($LlmProvider) {
        "groq" {
            $secretArgs += "groq-api-key=$LlmApiKey"
            $envVars += "GROQ_API_KEY=secretref:groq-api-key"
        }
        "gemini" {
            $secretArgs += "gemini-api-key=$LlmApiKey"
            $envVars += "GEMINI_API_KEY=secretref:gemini-api-key"
        }
        "openai" {
            $secretArgs += "openai-api-key=$LlmApiKey"
            $envVars += "OPENAI_API_KEY=secretref:openai-api-key"
        }
        "anthropic" {
            $secretArgs += "anthropic-api-key=$LlmApiKey"
            $envVars += "ANTHROPIC_API_KEY=secretref:anthropic-api-key"
        }
    }
}

Write-Host "==> Deploying Container App '$AppName' (1 vCPU, 2 GiB RAM, scale 0..2)..." -ForegroundColor Cyan
$appExists = Test-AzExists { az containerapp show --name $AppName --resource-group $ResourceGroup --only-show-errors }

if (-not $appExists) {
    $createArgs = @(
        "containerapp", "create",
        "--name", $AppName,
        "--resource-group", $ResourceGroup,
        "--environment", $EnvName,
        "--image", $Image,
        "--target-port", "8000",
        "--ingress", "external",
        "--cpu", "1.0",
        "--memory", "2.0Gi",
        "--min-replicas", "0",
        "--max-replicas", "2",
        "--env-vars"
    ) + $envVars

    if ($secretArgs.Count -gt 0) {
        $createArgs += "--secrets"
        $createArgs += $secretArgs
    }

    Invoke-AzChecked -ActionName "Container App creation" -Command { az @createArgs --only-show-errors }
} else {
    if ($secretArgs.Count -gt 0) {
        Invoke-AzChecked -ActionName "Setting Azure Container App secrets" -Command {
            az containerapp secret set --name $AppName --resource-group $ResourceGroup --secrets @secretArgs --only-show-errors
        }
    }
    Invoke-AzChecked -ActionName "Container App update" -Command {
        az containerapp update `
            --name $AppName `
            --resource-group $ResourceGroup `
            --image $Image `
            --cpu 1.0 `
            --memory 2.0Gi `
            --min-replicas 0 `
            --max-replicas 2 `
            --set-env-vars @envVars `
            --only-show-errors
    }
}

$fqdn = az containerapp show `
    --name $AppName `
    --resource-group $ResourceGroup `
    --query "properties.configuration.ingress.fqdn" `
    --output tsv
if ($LASTEXITCODE -ne 0 -or -not $fqdn) {
    Write-Error "Could not retrieve Container App FQDN."
    exit 1
}

$apiUrl = "https://$fqdn"
Write-Host ""
Write-Host "Deployment complete!" -ForegroundColor Green
Write-Host "  Backend HTTPS URL : $apiUrl" -ForegroundColor Yellow
Write-Host "  Health Endpoint   : $apiUrl/health" -ForegroundColor Yellow
Write-Host ""
Write-Host "Next step: Set VITE_API_BASE_URL=$apiUrl in Vercel (or Azure Static Web Apps) and re-run this script with -FrontendUrl https://your-frontend-url" -ForegroundColor Cyan
