import { useState } from 'react'
import type { FormEvent } from 'react'

import {
  ArrowLeft,
  UserRound,
  Save,
  LoaderCircle,
  AlertCircle,
} from 'lucide-react'

import { Link } from 'react-router-dom'

import { useAuth } from './useAuth'
import { useProfile } from './useProfile'
import { normalizeApiError } from '../../api/errors'

import type {
  ProfileResponse,
  ProfileUpdate,
} from './types'

interface ProfileFormProps {
  initialData: ProfileResponse
  email: string
  isSaving: boolean
  onSave: (payload: ProfileUpdate) => void
}

function ProfileForm({
  initialData,
  email,
  isSaving,
  onSave,
}: ProfileFormProps) {
  const [fullName, setFullName] =
    useState(initialData.full_name)

  const [education, setEducation] =
    useState(initialData.education ?? '')

  const [experience, setExperience] =
    useState(initialData.experience_years)

  const [country, setCountry] =
    useState(initialData.country ?? '')

  const [interests, setInterests] =
    useState(initialData.interests ?? '')

  const inputClass =
    'w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none focus:border-blue-500 disabled:opacity-50'

  function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()

    if (isSaving || !fullName.trim()) return

    onSave({
      full_name: fullName.trim(),
      education: education.trim() || null,
      experience_years: experience,
      country: country.trim() || null,
      interests: interests.trim() || null,
    })
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-6"
    >

      <div className="grid gap-6 md:grid-cols-2">

        <div>
          <label
            htmlFor="fullName"
            className="mb-2 block text-sm font-medium"
          >
            Full name
          </label>

          <input
            id="fullName"
            value={fullName}
            required
            maxLength={120}
            disabled={isSaving}
            onChange={(e) => setFullName(e.target.value)}
            className={inputClass}
          />
        </div>

        <div>
          <label
            htmlFor="email"
            className="mb-2 block text-sm font-medium"
          >
            Email address
          </label>

          <input
            id="email"
            type="email"
            value={email}
            readOnly
            className={`${inputClass} opacity-60`}
          />

          <p className="mt-2 text-xs text-slate-500">
            Your account email cannot be changed here.
          </p>
        </div>

        <div>
          <label
            htmlFor="education"
            className="mb-2 block text-sm font-medium"
          >
            Education
          </label>

          <input
            id="education"
            value={education}
            maxLength={255}
            disabled={isSaving}
            onChange={(e) => setEducation(e.target.value)}
            placeholder="Your educational background"
            className={inputClass}
          />
        </div>

        <div>
          <label
            htmlFor="experience"
            className="mb-2 block text-sm font-medium"
          >
            Years of experience
          </label>

          <input
            id="experience"
            type="number"
            min={0}
            max={80}
            step={1}
            required
            value={experience}
            disabled={isSaving}
            onChange={(e) =>
              setExperience(Number(e.target.value))
            }
            className={inputClass}
          />
        </div>

        <div>
          <label
            htmlFor="country"
            className="mb-2 block text-sm font-medium"
          >
            Country
          </label>

          <input
            id="country"
            value={country}
            maxLength={100}
            disabled={isSaving}
            onChange={(e) => setCountry(e.target.value)}
            placeholder="Enter your country"
            className={inputClass}
          />
        </div>

      </div>

      <div>
        <label
          htmlFor="interests"
          className="mb-2 block text-sm font-medium"
        >
          Career interests
        </label>

        <textarea
          id="interests"
          rows={5}
          value={interests}
          maxLength={2000}
          disabled={isSaving}
          onChange={(e) => setInterests(e.target.value)}
          placeholder="Describe your career interests and goals"
          className={inputClass}
        />

        <p className="mt-2 text-right text-xs text-slate-500">
          {interests.length}/2000 characters
        </p>
      </div>

      <div className="flex justify-end border-t border-slate-800 pt-6">

        <button
          type="submit"
          disabled={isSaving}
          className="flex items-center gap-2 rounded-lg bg-blue-600 px-6 py-3 font-medium transition hover:bg-blue-500 disabled:opacity-50"
        >
          {isSaving ? (
            <>
              <LoaderCircle
                size={18}
                className="animate-spin"
              />
              Saving...
            </>
          ) : (
            <>
              <Save size={18} />
              Save changes
            </>
          )}
        </button>

      </div>

    </form>
  )
}

export function ProfilePage() {
  const { user } = useAuth()
  const { profile, updateProfile } = useProfile()

  return (
    <main className="min-h-screen bg-slate-950 p-6 text-white">

      <section className="mx-auto max-w-4xl">

        <Link
          to="/dashboard"
          className="mb-8 inline-flex items-center gap-2 text-sm text-slate-400 hover:text-white"
        >
          <ArrowLeft size={18} />
          Back to dashboard
        </Link>

        <div className="mb-8 flex items-center gap-4">

          <div className="flex h-16 w-16 items-center justify-center rounded-full border border-blue-500/30 bg-blue-500/10">
            <UserRound
              size={32}
              className="text-blue-400"
            />
          </div>

          <div>
            <h1 className="text-3xl font-bold">
              My profile
            </h1>

            <p className="mt-2 text-slate-400">
              Manage your career identity.
            </p>
          </div>

        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-8">

          <h2 className="mb-8 text-xl font-semibold">
            Personal information
          </h2>

          {profile.isPending && (
            <div className="flex items-center gap-3 text-slate-400">
              <LoaderCircle className="animate-spin" />
              Loading your profile...
            </div>
          )}

          {profile.isError && (
            <div className="space-y-4">

              <div
                role="alert"
                className="flex items-center gap-3 text-red-400"
              >
                <AlertCircle />
                {normalizeApiError(profile.error).message}
              </div>

              <button
                type="button"
                onClick={() => void profile.refetch()}
                className="rounded-lg border border-slate-700 px-4 py-2"
              >
                Try again
              </button>

            </div>
          )}

          {profile.isSuccess && (
            <ProfileForm
              key={profile.data.user_id}
              initialData={profile.data}
              email={user?.email ?? ''}
              isSaving={updateProfile.isPending}
              onSave={(payload) =>
                updateProfile.mutate(payload)
              }
            />
          )}

        </div>

      </section>

    </main>
  )
}
