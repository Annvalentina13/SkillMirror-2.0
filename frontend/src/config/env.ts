const timeout = Number(
  import.meta.env.VITE_API_TIMEOUT_MS ?? 30000
)

if (!Number.isFinite(timeout) || timeout <= 0) {
  throw new Error('Invalid API timeout configuration')
}

export const env = Object.freeze({
  API_BASE_URL: import.meta.env.DEV
    ? '/backend'
    : import.meta.env.VITE_API_BASE_URL ?? '',

  API_TIMEOUT_MS: timeout,

  APP_NAME:
    import.meta.env.VITE_APP_NAME ?? 'SkillMirror',

  APP_VERSION:
    import.meta.env.VITE_APP_VERSION ?? '2.0.0',

  IS_DEVELOPMENT: import.meta.env.DEV,
})
