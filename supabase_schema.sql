-- Supabase schema for Hacktonix
-- Copy and paste into the Supabase SQL Editor

-- Create doctors table
CREATE TABLE IF NOT EXISTS doctors (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  specialty TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create patients table
CREATE TABLE IF NOT EXISTS patients (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  userId UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  age INTEGER,
  sex TEXT CHECK (sex IN ('Male', 'Female', 'Other')),
  latitude DECIMAL(10, 8),
  longitude DECIMAL(11, 8),
  state TEXT,
  city TEXT,
  createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create recordings table
CREATE TABLE IF NOT EXISTS recordings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  patientId UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
  userId UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  patientName TEXT NOT NULL,
  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  biomarkers JSONB DEFAULT '{}'::jsonb
);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_patients_userId ON patients(userId);
CREATE INDEX IF NOT EXISTS idx_recordings_userId ON recordings(userId);
CREATE INDEX IF NOT EXISTS idx_recordings_patientId ON recordings(patientId);
CREATE INDEX IF NOT EXISTS idx_patients_location ON patients(latitude, longitude)
  WHERE latitude IS NOT NULL AND longitude IS NOT NULL;

-- Enable Row-Level Security
ALTER TABLE doctors ENABLE ROW LEVEL SECURITY;
ALTER TABLE patients ENABLE ROW LEVEL SECURITY;
ALTER TABLE recordings ENABLE ROW LEVEL SECURITY;

-- Doctors policies
DROP POLICY IF EXISTS "Doctors can view own profile" ON doctors;
DROP POLICY IF EXISTS "Doctors can insert own profile" ON doctors;
DROP POLICY IF EXISTS "Doctors can update own profile" ON doctors;

CREATE POLICY "Doctors can view own profile" ON doctors
  FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Doctors can insert own profile" ON doctors
  FOR INSERT WITH CHECK (auth.uid() = id);

CREATE POLICY "Doctors can update own profile" ON doctors
  FOR UPDATE USING (auth.uid() = id) WITH CHECK (auth.uid() = id);

-- Patients policies
DROP POLICY IF EXISTS "Users can view their own patients" ON patients;
DROP POLICY IF EXISTS "Users can insert their own patients" ON patients;
DROP POLICY IF EXISTS "Users can update their own patients" ON patients;
DROP POLICY IF EXISTS "Users can delete their own patients" ON patients;

CREATE POLICY "Users can view their own patients" ON patients
  FOR SELECT USING (auth.uid() = userId);

CREATE POLICY "Users can insert their own patients" ON patients
  FOR INSERT WITH CHECK (auth.uid() = userId);

CREATE POLICY "Users can update their own patients" ON patients
  FOR UPDATE USING (auth.uid() = userId) WITH CHECK (auth.uid() = userId);

CREATE POLICY "Users can delete their own patients" ON patients
  FOR DELETE USING (auth.uid() = userId);

-- Recordings policies
DROP POLICY IF EXISTS "Users can view their own recordings" ON recordings;
DROP POLICY IF EXISTS "Users can insert their own recordings" ON recordings;
DROP POLICY IF EXISTS "Users can delete their own recordings" ON recordings;

CREATE POLICY "Users can view their own recordings" ON recordings
  FOR SELECT USING (auth.uid() = userId);

CREATE POLICY "Users can insert their own recordings" ON recordings
  FOR INSERT WITH CHECK (auth.uid() = userId);

CREATE POLICY "Users can delete their own recordings" ON recordings
  FOR DELETE USING (auth.uid() = userId);
