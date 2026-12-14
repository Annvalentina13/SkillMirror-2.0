import { useState } from 'react'
import type { FormEvent } from 'react'
import { Search } from 'lucide-react'

import type {
  Country,
  EmploymentType,
  OpportunitySearch,
} from './api'

import { parseSkills } from '../skills/api'

import {
  inputClass,
  buttonClass,
} from '../../components/ui/Common'

const countries: { code: Country; name: string }[] = [
  { code: 'in', name: 'India' },
  { code: 'gb', name: 'United Kingdom' },
  { code: 'us', name: 'United States' },
  { code: 'ca', name: 'Canada' },
  { code: 'au', name: 'Australia' },
  { code: 'de', name: 'Germany' },
  { code: 'fr', name: 'France' },
  { code: 'sg', name: 'Singapore' },
  { code: 'nl', name: 'Netherlands' },
  { code: 'nz', name: 'New Zealand' },
]

export function SearchForm({
  pending,
  onSubmit,
  label = 'Search opportunities',
}: {
  pending: boolean
  onSubmit: (payload: OpportunitySearch) => void
  label?: string
}) {
  const [query, setQuery] = useState('')
  const [location, setLocation] = useState('')
  const [country, setCountry] = useState<Country>('in')
  const [type, setType] = useState<EmploymentType>('all')
  const [skills, setSkills] = useState('')

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (
      pending ||
      query.trim().length < 2 ||
      parseSkills(skills).length > 300
    ) return

    onSubmit({
      query: query.trim(),
      location: location.trim(),
      country,
      employment_type: type,
      skills: parseSkills(skills),
      page: 1,
      page_size: 20,
    })
  }

  return (
    <form onSubmit={submit} className="space-y-5">
      <fieldset disabled={pending} className="space-y-5">

        <div className="grid gap-4 md:grid-cols-2">
          <label className="block space-y-2">
            <span className="text-sm">Job title or keywords</span>
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              minLength={2}
              maxLength={150}
              required
              placeholder="Python Developer"
              className={inputClass}
            />
          </label>

          <label className="block space-y-2">
            <span className="text-sm">Location (optional)</span>
            <input
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              maxLength={150}
              placeholder="Chennai"
              className={inputClass}
            />
          </label>

          <label className="block space-y-2">
            <span className="text-sm">Country</span>
            <select
              value={country}
              onChange={(e) => setCountry(e.target.value as Country)}
              className={inputClass}
            >
              {countries.map((item) => (
                <option key={item.code} value={item.code}>
                  {item.name}
                </option>
              ))}
            </select>
          </label>

          <label className="block space-y-2">
            <span className="text-sm">Employment type</span>
            <select
              value={type}
              onChange={(e) =>
                setType(e.target.value as EmploymentType)
              }
              className={inputClass}
            >
              <option value="all">All types</option>
              <option value="full_time">Full-time</option>
              <option value="part_time">Part-time</option>
              <option value="contract">Contract</option>
              <option value="internship">Internship</option>
            </select>
          </label>
        </div>

        <label className="block space-y-2">
          <span className="text-sm">Your skills (optional)</span>
          <textarea
            rows={3}
            value={skills}
            onChange={(e) => setSkills(e.target.value)}
            placeholder="Python, SQL, React, Git..."
            className={inputClass}
          />
        </label>

        <button
          type="submit"
          disabled={
            pending ||
            query.trim().length < 2 ||
            parseSkills(skills).length > 300
          }
          className={buttonClass}
        >
          <Search size={18} />
          {pending ? 'Processing...' : label}
        </button>

      </fieldset>
    </form>
  )
}
