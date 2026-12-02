# Data Dictionary

Source: *ADSSU 2026 Participant Experience and Satisfaction Survey (Responses)*,
sheet `Form Responses 1`, 14 rows x 23 columns. The dashboard renames the long
form headers to the short names below (`mining.COLUMN_MAP`).

Rating scale for all numeric items: **1 = lowest / strongly disagree, 5 = highest / strongly agree.**

## Respondent and attendance

| Short name | Original question | Type | Values / notes |
|---|---|---|---|
| `timestamp` | Timestamp | datetime | Auto-recorded by Google Forms |
| `category` | 1. What is your participant category? | categorical | Student participant, Audience/Spectator |
| `activities` | 2. What activity or activities did you attend? | text / multi-select | Opening program, Performance, Competition, Cultural presentation; contains one free-text entry |
| `days_attended` | How many days did you attend? | ordinal | 1 Day, 2 Days, 3 Day, 4 Day or more |
| `attended_planned` | Were you able to attend the activities you planned to attend? | categorical | Yes, all of them / Some of them / No |

## Satisfaction items (1-5)

| Short name | Original question |
|---|---|
| `Overall organization` | How satisfied are you with the overall organization? |
| `Scheduling & time management` | ...scheduling and time management of the activities? |
| `Venue & facilities` | ...the venue and event facilities? |
| `Sound system & equipment` | ...the sound system and other equipment? |
| `Cleanliness & comfort` | ...cleanliness and comfort of the event area? |
| `Safety & security` | ...safety and security during the event? |

## Agreement statements (1-5)

| Short name | Original statement |
|---|---|
| `Activities well organized` | The activities were organized properly. |
| `Schedule clear` | The event schedule was clear and easy to follow. |
| `Venue suitable` | The venue was suitable for the activities. |
| `Facilities sufficient` | The facilities and equipment were sufficient for the event. |
| `Felt safe & comfortable` | I felt safe and comfortable during the event. |
| `Enjoyable & meaningful` | The event provided an enjoyable and meaningful experience. |

## Problems, feedback, and recommendation

| Short name | Original question | Type | Notes |
|---|---|---|---|
| `had_problems` | Did you experience any problems? | Yes / No | Some "No" answers still have problems selected in `problems` |
| `problems` | What problems did you encounter? (select all) | multi-select | Comma-separated; options include Lack of seating or crowded venue, Cleanliness concerns, Delayed or changed schedules, Difficulty finding the activity location, Poor sound system or equipment, No problems encountered |
| `improve_aspects` | Which aspect needs the most improvement? | multi-select | Time management, Venue and facilities, Event organization, Sound system and equipment, Cleanliness, Information and announcements, Safety and security |
| `liked_most` | What did you like most? | free text | 1 missing |
| `suggestions` | What suggestions can you give? | free text | Optional; most are blank |
| `recommend` | Would you recommend future Pasigarbo events to other students? | Yes / Maybe / No | |

## Derived columns (created by the dashboard)

| Column | Definition |
|---|---|
| `Satisfaction index` | Mean of the 12 rated items per respondent (1-5) |
| `recommend_score` | Yes = 1, Maybe = 0.5, No = 0 |
| `cluster` | K-Means cluster label (only in the exported file after clustering) |

## Data quality notes

- Multi-select answers are stored as comma-separated text and are split by `mining.split_multi`.
- One `problems` value had a trailing comma; cleaning removes it.
- The Google Form allowed free text in some fields, so a few answers are not informative ("none", "nice", "secret").
