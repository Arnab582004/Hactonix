# Supabase Integration Guide

## Overview
This application uses Supabase for secure cloud storage, authentication, patient management, heatmap visualization, and row-level security.

## Setup Instructions

### 1. Create a Supabase Project
1. Sign up at Supabase.
2. Create a new project.
3. Choose a strong password.
4. Select a region close to your users.

### 2. Get Your API Keys
1. Open Settings -> API.
2. Copy the Project URL.
3. Copy the Anon Key.
4. Do not use the service role key in frontend code.

### 3. Create Database Tables
Run the SQL from `supabase_schema.sql` in the SQL Editor.

### 4. Enable Row-Level Security
Enable RLS on the doctors, patients, and recordings tables.

### 5. Configure Environment Variables
Create `.env.local` in the project root:

```env
VITE_SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
VITE_SUPABASE_ANON_KEY=YOUR_ANON_KEY_HERE
```

### 6. Install Dependencies
```bash
npm install
```

## Security Features
- Row-Level Security on all tables
- Supabase Auth for doctors
- Encrypted transport over HTTPS
- Optional encryption at rest

## Data Access Policies
- Doctors can view only their own profile.
- Doctors can view only patients they created.
- Doctors can view only their own recordings.

## Monitoring and Maintenance
- Review logs regularly.
- Keep dependencies updated.
- Verify backup availability.

## Troubleshooting
- Missing environment variables: check `.env.local` and restart the server.
- Permission denied: verify RLS and auth state.
- Heatmap not showing: ensure location fields are set.

## Data Migration from LocalStorage
If you had localStorage data, migrate it once and then clear the old keys.

## Next Steps
1. Test signup and login.
2. Add a patient with location.
3. Verify the heatmap.
4. Confirm data isolation with multiple accounts.

## Support
- Supabase Docs
- Row-Level Security Guide
- Project documentation in the repo root
