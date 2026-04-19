# Regional Analytics Setup Guide

## Overview
Regional Analytics provides AI-powered health insights by aggregating patient biomarker data by region without exposing individual patient information.

## Setup Steps

### 1. Get OpenRouter API Key
1. Visit openrouter.ai.
2. Sign up and create a key.
3. Copy the API key.

### 2. Configure in the App
1. Open the Regional Analytics page.
2. Click Configure API.
3. Paste the OpenRouter key.
4. Save the key.

### 3. Generate Regional Reports
1. Select a region on the map.
2. View the regional stats sidebar.
3. Click Generate AI Report.
4. Review the summary, findings, recommendations, and priority level.

## Data Privacy

### Included in Reports
- Aggregate statistics
- Mean and standard deviation values
- Age distribution
- Gender distribution
- Patient counts
- Recording frequency

### Not Included
- Patient names
- Individual diagnoses
- Medications
- Exact ages tied to a person
- Any direct identifiers

## Understanding the Reports
- Low: stable biomarker trends
- Medium: moderate variance
- High: elevated risk or inconsistency

## Map Visualization
- Green: low risk
- Yellow: medium risk
- Red: high risk
- Larger circles represent more recordings

## API Security Notes
The current browser-based key storage is acceptable for development, but production should move the API call to a backend service.

## Troubleshooting
- Configure the API key first if prompted.
- Verify you have OpenRouter credits.
- Ensure patients have location data.
- Confirm region selection is available.

## Advanced: Customizing AI Instructions
Update the system prompt in `src/utils/openRouterClient.ts` to change report style or output format.

## Support
- OpenRouter documentation
- Regional Analytics feature logs in the browser console
