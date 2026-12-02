-- EGID0 initial PostgreSQL schema baseline. Review and adapt before deployment.
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE organizations (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  legal_name text NOT NULL,
  display_name text NOT NULL,
  status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended','closed')),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE user_profiles (
  id uuid PRIMARY KEY,
  organization_id uuid REFERENCES organizations(id),
  display_name text NOT NULL,
  email text UNIQUE,
  preferred_locale text NOT NULL DEFAULT 'ar' CHECK (preferred_locale IN ('ar','en')),
  status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','locked','disabled')),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE platform_modules (
  module_key text PRIMARY KEY,
  display_name_ar text NOT NULL,
  display_name_en text NOT NULL,
  state text NOT NULL CHECK (state IN ('planned','under_test','enabled','paused','scheduled','retired')),
  updated_at timestamptz NOT NULL DEFAULT now(),
  updated_by uuid REFERENCES user_profiles(id)
);

CREATE TABLE inquiries (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id uuid NOT NULL REFERENCES organizations(id),
  created_by uuid NOT NULL REFERENCES user_profiles(id),
  reference_code text NOT NULL UNIQUE,
  asset_type text NOT NULL,
  transaction_type text NOT NULL CHECK (transaction_type IN ('sale','lease','either')),
  area_min numeric(14,2),
  area_max numeric(14,2),
  area_unit text NOT NULL DEFAULT 'sqm',
  value_min numeric(16,2),
  value_max numeric(16,2),
  currency char(3) NOT NULL DEFAULT 'EGP',
  value_basis text CHECK (value_basis IN ('total','per_sqm','monthly','annual')),
  length_m numeric(10,2),
  width_m numeric(10,2),
  height_m numeric(10,2),
  structure_type text CHECK (structure_type IN ('steel_gable','reinforced_concrete','other','unknown')),
  electrical_capacity text,
  utilities jsonb NOT NULL DEFAULT '{}'::jsonb,
  location_data jsonb NOT NULL DEFAULT '{}'::jsonb,
  civil_defence_status text,
  license_status text CHECK (license_status IN ('valid','renewed','renewal_required','expired','unavailable','under_review')),
  notes text,
  status text NOT NULL DEFAULT 'submitted' CHECK (status IN ('draft','submitted','validating','matching','awaiting_customer','in_progress','closed','rejected')),
  is_demo boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (area_min IS NULL OR area_max IS NULL OR area_min <= area_max),
  CHECK (value_min IS NULL OR value_max IS NULL OR value_min <= value_max)
);

CREATE TABLE official_responses (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inquiry_id uuid NOT NULL REFERENCES inquiries(id),
  version integer NOT NULL,
  body_ar text,
  body_en text,
  status text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','in_review','approved','sent','rejected')),
  created_by uuid NOT NULL REFERENCES user_profiles(id),
  approved_by uuid REFERENCES user_profiles(id),
  approved_at timestamptz,
  sent_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (inquiry_id, version),
  CHECK (status <> 'approved' OR (approved_by IS NOT NULL AND approved_at IS NOT NULL)),
  CHECK (status <> 'sent' OR sent_at IS NOT NULL)
);

CREATE TABLE restricted_media_records (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inquiry_id uuid NOT NULL REFERENCES inquiries(id),
  media_kind text NOT NULL CHECK (media_kind IN ('voice','registration_evidence')),
  storage_object_key text NOT NULL UNIQUE,
  transcript text,
  scan_status text NOT NULL DEFAULT 'quarantined' CHECK (scan_status IN ('quarantined','clean','blocked','review_required')),
  review_status text NOT NULL DEFAULT 'pending' CHECK (review_status IN ('pending','approved','rejected')),
  retention_until timestamptz,
  created_by uuid NOT NULL REFERENCES user_profiles(id),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE audit_events (
  id bigserial PRIMARY KEY,
  actor_id uuid REFERENCES user_profiles(id),
  organization_id uuid REFERENCES organizations(id),
  action text NOT NULL,
  target_type text NOT NULL,
  target_id text NOT NULL,
  correlation_id text,
  metadata jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX inquiries_org_created_idx ON inquiries(organization_id, created_at DESC);
CREATE INDEX inquiries_status_idx ON inquiries(status);
CREATE INDEX audit_target_idx ON audit_events(target_type, target_id, created_at DESC);

-- RLS is enabled here as a reminder; policies must be completed and tested
-- against the selected authentication provider before any data is used.
ALTER TABLE inquiries ENABLE ROW LEVEL SECURITY;
ALTER TABLE official_responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE restricted_media_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_events ENABLE ROW LEVEL SECURITY;

-- Intentionally no permissive policies are created in this starter migration.
-- Until scoped policies exist, access is denied to ordinary roles by default.
