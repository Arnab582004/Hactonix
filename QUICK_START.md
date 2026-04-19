# Supabase Integration - Quick Start Guide

## What's Been Implemented
- Supabase backend integration
- Secure authentication with bcrypt and JWT
- Patient management with location fields
- Heatmap visualization over India
- Multi-layer security and RLS

## How to Get Started
1. Create a Supabase project.
2. Copy the Project URL and Anon Key.
3. Add them to `.env.local`.
4. Run the SQL from `supabase_schema.sql`.
5. Install dependencies.
6. Start the app.
7. Test with a doctor account.

## File Structure
- `src/services/supabaseClient.ts`
- `src/components/HeatmapComponent.tsx`
- `src/contexts/AuthContext.tsx`
- `src/contexts/PatientStore.tsx`
- `src/pages/Login.tsx`

## Key Data Models

### Doctors
```javascript
{
  id: 'uuid',
  name: 'Dr. Jane Smith',
  email: 'jane@clinic.com',
  specialty: 'Cardiologist',
  created_at: '2026-03-24T10:00:00Z'
}
```

### Patients
```javascript
{
  id: 'uuid',
  userId: 'uuid',
  name: 'John Doe',
  age: 45,
  sex: 'Male',
  latitude: 28.7041,
  longitude: 77.1025,
  state: 'Delhi',
  city: 'New Delhi',
  createdAt: '2026-03-24T10:00:00Z'
}
```

### Recordings
```javascript
{
  id: 'uuid',
  patientId: 'uuid',
  userId: 'uuid',
  patientName: 'John Doe',
  timestamp: '2026-03-24T10:30:00Z',
  biomarkers: {
    SpO2: 98.5,
    HR: 72
  }
}
```

## Security: What's Protected?
- Doctor data is isolated by RLS.
- Credentials are handled by Supabase Auth.
- Location data is only visible to the owning doctor.
- Heatmap rendering stays client-side.

## Common Tasks

### Add a New Patient
```typescript
const { addPatient } = usePatientStore();

await addPatient({
  name: 'Patient Name',
  age: 45,
  sex: 'Male',
  latitude: 28.7041,
  longitude: 77.1025,
  state: 'Delhi',
  city: 'New Delhi'
});
```

### View Patient Heatmap
- Open Patient Management.
- Click the heatmap button.
- Review the Indian map and markers.

### Migrate from LocalStorage
```typescript
const oldPatients = JSON.parse(localStorage.getItem('spectru_patients') || '[]');
for (const patient of oldPatients) {
  await addPatient(patient);
}
localStorage.removeItem('spectru_patients');
localStorage.removeItem('spectru_recordings');
```

## Troubleshooting
- Restart the dev server after adding `.env.local`.
- Check that latitude and longitude are set.
- Verify tables were created in Supabase.

## Performance Tips
- Index location queries.
- Limit heatmap data to recent patients.
- Use pagination for large record sets.

## Summary
The app is ready for secure, cloud-based patient storage with heatmap support and doctor-level data isolation.
