# Credit-Safe Deployment Guide (Azure for Students + Free Frontend)

This deployment setup is specifically engineered to keep **ATS Resume Analyzer** live as a portfolio showcase while protecting your **\$100 Azure for Students credit** so you can save it for other projects.

---

## Why This Setup Burns ~\$0/Month While Idle

| Component | Service Used | Credit Cost | How Over-Usage Is Avoided |
| --- | --- | --- | --- |
| **Frontend (`frontend/`)** | **Vercel Free Tier** *(or Azure Static Web Apps Free)* | **\$0/mo** | Static SPA CDN with automatic HTTPS & SPA rewrites (`vercel.json` / `staticwebapp.config.json`) |
| **Docker Image Hosting** | **GitHub Container Registry (`ghcr.io`)** | **\$0/mo** | Built automatically by `.github/workflows/publish-backend.yml`; avoids Azure Container Registry (saves **\$5/mo**) |
| **Backend (`backend/`)** | **Azure Container Apps (Consumption)** | **~\$0–1/mo** | `1 vCPU / 2 GiB`, `--min-replicas 0 --max-replicas 2` (scales to 0 when idle) + `180k vCPU-s` & `360k GiB-s` free every month |
| **Container Logging** | `--logs-destination none` | **\$0/mo** | Skips creating a Log Analytics Workspace so log ingestion never silently eats credits |
| **Model Weights** | Preloaded in Docker image (`HF_HUB_OFFLINE=1`) | **\$0/mo** | `BAAI/bge-small-en-v1.5` loads directly from local container disk (zero Hugging Face egress/downloads on cold starts) |

---

## Manual Steps (One-Time Setup — ~10 Minutes)

### Step 1: Make Your Published GHCR Backend Image Public (20 seconds)
1. Push to `main` (or open **GitHub → Actions → Publish Backend Container → Run workflow**) and wait ~4 minutes for the first image build to finish.
2. On GitHub, open your profile **Packages → `ats-resume-analyzer-api` → Package settings → Danger Zone → Change visibility → Public**.
   *(Making the image public lets Azure pull it for free without creating a paid Azure Container Registry or storing PAT tokens.)*

### Step 2: Deploy Backend to Azure Container Apps (3 minutes)
1. Install [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli-windows) (if not already installed) and log in with your Student account:
   ```powershell
   az login
   ```
2. Run the credit-safe deployment script from the repo root (pick the Azure region allowed for your student subscription, e.g. `centralindia`, `eastus`, `southeastasia`, or `uksouth`):
   ```powershell
   # Option A: Deterministic rule-based rewrites (no LLM key needed)
   .\deploy\azure-deploy.ps1 -Location centralindia

   # Option B: With Groq or Gemini facts-only LLM rewrites (stored securely as Azure Secret)
   .\deploy\azure-deploy.ps1 -Location centralindia -LlmProvider groq -LlmApiKey "gsk_your_key_here"
   ```
3. Copy the printed **Backend HTTPS URL**, e.g.:
   `https://ats-resume-analyzer-api.<random>.centralindia.azurecontainerapps.io`
4. Open `https://<your-backend-url>/health` in your browser — you should see `{"status":"ok", ...}`.

### Step 3: Deploy Frontend on Vercel Free Tier (2 minutes)
1. Go to [vercel.com/new](https://vercel.com/new) and import `abdulrehman1610/ATS-Resume-Analyzer`.
2. Set **Root Directory** to `frontend`.
3. Add one Environment Variable:
   - **Key:** `VITE_API_BASE_URL`
   - **Value:** `https://ats-resume-analyzer-api.<random>.centralindia.azurecontainerapps.io` *(no trailing slash)*
4. Click **Deploy**. Copy your live Vercel HTTPS URL (e.g. `https://ats-resume-analyzer.vercel.app`).

*(Prefer keeping the frontend inside Azure too? Create an **Azure Static Web App (Free Plan)** connected to GitHub with App location = `frontend` and Output location = `dist` — `frontend/public/staticwebapp.config.json` is already configured.)*

### Step 4: Lock CORS on Azure to Your Live Frontend URL (30 seconds)
Run this once with your exact Vercel URL (no trailing slash):
```powershell
az containerapp update `
  --name ats-resume-analyzer-api `
  --resource-group rg-ats-resume-analyzer `
  --set-env-vars "CORS_ORIGINS=https://your-app.vercel.app"
```

### Step 5: Set a \$5 Credit Safety Budget Alert in Azure Portal (1 minute)
1. Open **Azure Portal → Cost Management + Billing → Budgets → + Add**.
2. Set **Budget amount** = `\$5` (monthly) and add your email for `50%` and `80%` alerts.
   *(Gives you instant peace of mind that your \$100 student credits are protected for your other projects.)*

---

## Day-to-Day Operations

### Before a Live Demo / University Presentation (Zero Cold Start)
Temporarily keep 1 warm replica during your demo window, then switch back to `0` afterward:
```powershell
# Warm up 10 min before demo (0s cold start)
az containerapp update --name ats-resume-analyzer-api --resource-group rg-ats-resume-analyzer --min-replicas 1

# Turn scale-to-zero back on after demo (~$0/mo)
az containerapp update --name ats-resume-analyzer-api --resource-group rg-ats-resume-analyzer --min-replicas 0
```

### Pulling a New Backend Release After `git push`
#### Automatic (Recommended — 1-Time Setup)
`publish-backend.yml` automatically deploys every new `backend/**` push to Azure once you add the `AZURE_CREDENTIALS` repository secret:
1. Create a least-privilege Service Principal scoped only to `rg-ats-resume-analyzer`:
   ```powershell
   az ad sp create-for-rbac `
     --name "gh-ats-resume-analyzer" `
     --role contributor `
     --scopes /subscriptions/YOUR_SUBSCRIPTION_ID/resourceGroups/rg-ats-resume-analyzer `
     --json-auth
   ```
2. Copy the JSON output and save it in **GitHub Repo → Settings → Secrets and variables → Actions → New repository secret** as **`AZURE_CREDENTIALS`**.

#### Manual Fallback
Once GitHub Actions finishes building `:latest`:
```powershell
az containerapp update `
  --name ats-resume-analyzer-api `
  --resource-group rg-ats-resume-analyzer `
  --image ghcr.io/abdulrehman1610/ats-resume-analyzer-api:latest
```

### Viewing Live Container Logs (Without Log Analytics Cost)
```powershell
az containerapp logs show --name ats-resume-analyzer-api --resource-group rg-ats-resume-analyzer --follow
```

### Tear Down Everything Cleanly (Zero Leftover Resources)
```powershell
az group delete --name rg-ats-resume-analyzer --yes --no-wait
```
