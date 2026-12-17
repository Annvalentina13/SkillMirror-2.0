# Database design

PostgreSQL schema `skillmirror`; Alembic version table in schema `migration`. UUID keys, explicit foreign keys, check constraints and timestamp mixins follow the existing ORM conventions.

| Table | Role |
|---|---|
| users | Accounts |
| user_profiles | User profile |
| careers | Career catalogue |
| skills | Skill catalogue |
| career_skills | Career-to-skill mapping |
| user_skills | User-to-skill mapping |
| resumes | Resume records |
| career_bookmarks | Saved careers |
| opportunity_bookmarks | Saved opportunities |
| job_applications | Application tracking |
| generated_questions | Persistent assessment/interview items |

## Generated questions
`id`, `user_id`, `question_type`, `skill`, `difficulty`, `prompt`, `payload` (JSONB), `provider`, `model`, `created_at`, `updated_at`. Owner FK references users with cascade deletion. Composite index on user_id and question_type. Check constraints restrict question type and difficulty and disallow blank skill/prompt. Private payload stores options, correct index and explanation or reference and concepts. Repository filters by ID, user and type; this is application-layer isolation, not PostgreSQL row-level security.

Migration sequence: `58dd60461af5` core → `f14ba0b713ab` opportunity bookmarks → `3a17e50069d6` job applications → `3faecd2ef50e` generated questions. Application and migration roles are separate. Verify current migration head and grants after installation.
