# Supabase Integration - Step-by-Step Guide

## Step 1: Create Supabase Account and Project
1. Go to supabase.com and sign up.
2. Create a new project.
3. Choose a strong database password.
4. Select a region close to your users.

## Step 2: Get Your API Keys
1. Open Settings -> API in Supabase.
2. Copy the Project URL.
3. Copy the Anon Key.
4. Do not use the service role key in frontend code.

## Step 3: Configure Your Application
Create or edit `.env.local` in the project root:

```env
VITE_SUPABASE_URL=https://your-project-id.supabase.co
VITE_SUPABASE_ANON_KEY=your_anon_key_here
```

## Step 4: Create Database Schema
1. Open SQL Editor in Supabase.
2. Copy the SQL from `supabase_schema.sql`.
3. Paste it into the editor.
4. Run the script.

## Step 5: Install Dependencies
```bash
npm install
```

## Step 6: Start the Application
```bash
npm run dev
```

## Step 7: Test the Application
1. Open the login page.
2. Sign up a test doctor account.
3. Add a patient with location data.
4. Open the heatmap and verify the patient appears.
5. Log in with a second account and confirm data isolation.

## Troubleshooting
- Missing environment variables: confirm `.env.local` exists and restart the dev server.
- Heatmap does not show: verify both latitude and longitude are present.
- Permission denied: check RLS policies and auth status.

## What Got Created
- doctors table
- patients table
- recordings table
- RLS policies

## Key Files for Reference
- `src/services/supabaseClient.ts`
- `src/contexts/AuthContext.tsx`
- `src/contexts/PatientStore.tsx`
- `src/components/HeatmapComponent.tsx`
- `supabase_schema.sql`

## Support
- Supabase Docs
- Row-Level Security Guide
- Project documentation in the repo root
