# DatingApp --- executionPhase2.md

# Phase 2 --- Advanced Dating Experience

This document contains the execution prompts for building DatingApp
Phase 2 one task at a time.

The prompts are intentionally **small and single-purpose** so each task
can be executed, tested, reviewed, and committed independently.

------------------------------------------------------------------------

# Phase 2 Product Goal

DatingApp should evolve from the Phase 1 authentication/profile
foundation into a complete dating experience:

``` text
Register / Login
      ↓
Strong Profile
      ↓
Dating Preferences
      ↓
Discovery
      ↓
Like / Pass
      ↓
Mutual Like
      ↓
Match
      ↓
Chat
      ↓
AI-assisted conversation
```

The product should also eventually support:

``` text
Daily Like Limit
Premium Subscription
Payment
Super Like
Who Liked You
Rewind
Advanced Filters
Notifications
Block
Report
Unmatch
Profile Verification
AI Profile Assistance
Compatibility
Smart Discovery
Admin / Moderation
```

------------------------------------------------------------------------

# Important Development Rules

## 1. Build one prompt at a time

Do not execute the whole document in one task.

Recommended workflow:

``` text
Prompt 01
    ↓
Test
    ↓
Review
    ↓
Commit
    ↓
Prompt 02
    ↓
Test
    ↓
Review
    ↓
Commit
```

## 2. Existing architecture must be preserved

Current architecture:

``` text
DatingApp/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── data/
│   ├── tests/
│   └── requirements.txt
│
├── mobile/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── constants/
│   │   └── services/
│   └── package.json
│
├── README.md
├── chat-messaging.md
├── development-admin.md
├── phase2-regression-report.md
├── supabase-readiness.md
└── test-data.md
```

Current technology:

``` text
Backend:
Python
FastAPI
Pydantic
JWT
Repository layer
Service layer
CSV persistence

Mobile:
React Native
Expo
TypeScript
```

## 3. CSV remains the development persistence layer

Do NOT migrate to Supabase during Phase 2 feature development.

The current repository/data layer must remain compatible with:

``` text
users.csv
profiles.csv
preferences.csv
likes.csv
matches.csv
messages.csv
```

Supabase migration is a separate future phase.

Do not replace CSV with Supabase merely because a new feature is being
implemented.

## 4. Do not break existing Phase 1 functionality

Every prompt must preserve:

``` text
Registration
Login
JWT authentication
/auth/me
Profile CRUD
Existing mobile/backend communication
Existing tests
```

## 5. Use the existing architecture

Prefer:

``` text
API route
   ↓
Schema
   ↓
Service
   ↓
Repository
   ↓
CSV
```

Do not put business logic directly inside route handlers unless the
existing architecture already requires it.

## 6. Every prompt must include testing

For every feature:

``` text
Happy path
Invalid input
Unauthorized access
Duplicate operation
Ownership/security
Relevant edge cases
```

Run the existing test suite after implementation.

Do not delete or weaken tests simply to make them pass.

## 7. Avoid premature complexity

Do not introduce:

``` text
Microservices
Kubernetes
Redis
Kafka
Complex event systems
Unnecessary external services
```

unless a later prompt explicitly requires them.

------------------------------------------------------------------------

# Prompt 01 --- Strong Dating Profile Backend

## Goal

Expand the current basic profile into a richer dating profile while
preserving existing profile APIs and compatibility.

## Requirements

Inspect the existing profile implementation first.

Add appropriate profile fields such as:

``` text
name
date_of_birth
gender
bio
occupation
city
profile_image_url
```

and extend it with carefully designed fields for:

``` text
education
height
languages
interests
hobbies
dating_intention
smoking
drinking
diet
fitness
pets
relationship_preferences
profile_prompts
```

Do not blindly add every field if the existing architecture suggests a
better normalized representation.

Prefer separate domain structures where appropriate instead of creating
one extremely large flat object.

## Important

-   Preserve existing profile creation.
-   Preserve existing profile retrieval.
-   Preserve existing profile update.
-   Existing clients should not break unnecessarily.
-   Validate fields with Pydantic.
-   Keep ownership based on the authenticated user.
-   Never trust a client-supplied user ID for ownership.
-   Do not implement profile photo upload yet.
-   Do not implement discovery yet.
-   Do not implement dating preferences as a separate feature yet unless
    required for the profile model.

## Tests

Add/update tests for:

``` text
Create expanded profile
Read expanded profile
Update individual fields
Invalid values
Missing optional fields
Unauthorized access
Duplicate profile
Ownership protection
Backward compatibility with existing profile data
```

Run:

``` bash
pytest -v
```

## Final report

Return:

``` text
Files changed
Schema changes
API changes
Tests added
Tests passed
Any compatibility concerns
```

------------------------------------------------------------------------

# Prompt 02 --- Strong Dating Profile Mobile UI

## Goal

Build a polished multi-section dating profile experience in the mobile
application.

## Requirements

Do not create one giant form.

Use logical sections such as:

``` text
Basic Information
About Me
Lifestyle
Interests
Dating Intent
Prompts
Photos
```

The UI should feel like a real dating application rather than an admin
form.

Support:

``` text
View profile
Edit profile
Save profile
Validation errors
Loading states
API errors
Success feedback
```

Use the existing navigation and component architecture.

Do not introduce a new navigation architecture unless the existing one
genuinely cannot support the feature.

## UX expectations

The profile should be:

``` text
Clean
Mobile friendly
Easy to edit
Visually attractive
Progressive rather than overwhelming
```

Show profile completeness where practical.

Do not implement real image upload infrastructure yet.

Use the existing `profile_image_url` mechanism until the dedicated
media-storage task.

## Testing

Verify:

``` text
Profile loads
Profile edits save
Validation works
API failures are handled
Unauthenticated state is handled
Existing login/register flows still work
```

------------------------------------------------------------------------

# Prompt 03 --- Profile Prompts and Interests

## Goal

Make profiles more expressive and useful for future matching.

## Requirements

Add support for profile prompts such as:

``` text
A perfect weekend for me is...
My ideal first date is...
Two truths and a lie...
The quickest way to win me over is...
I am known for...
```

Allow users to select/use a limited number of prompts and provide
answers.

Add structured interests.

Example categories:

``` text
Travel
Music
Movies
Sports
Fitness
Food
Technology
Books
Gaming
Photography
Art
Pets
```

Do not hardcode an unnecessarily huge taxonomy.

Design the model so categories/interests can be expanded later.

## Important

Interests must be structured data rather than only a comma-separated bio
string because future discovery and compatibility features will use
them.

## Tests

Test:

``` text
Create prompts
Update prompts
Remove prompts
Invalid prompt count
Empty answers
Interest selection
Duplicate interests
Unauthorized access
```

------------------------------------------------------------------------

# Prompt 04 --- Dating Preferences Backend

## Goal

Implement a dedicated dating-preference system.

## Requirements

Create/update the user's preferences for:

``` text
Preferred gender
Minimum age
Maximum age
Maximum distance
Dating intention
Lifestyle preferences where applicable
Interest preferences where applicable
```

Keep preferences separate from the public profile.

The system must distinguish:

``` text
My profile
```

from:

``` text
Who I want to discover
```

## API

Design RESTful protected endpoints consistent with the existing
application.

Possible structure:

``` text
GET /preferences/me
POST /preferences
PUT /preferences/me
```

Use the actual existing API conventions rather than blindly copying
these paths.

## Validation

Enforce sensible rules such as:

``` text
min_age <= max_age
valid age range
non-negative distance
valid preference values
```

## Security

Only the authenticated user can read/update their own preferences.

## Tests

Cover:

``` text
Create
Read
Update
Invalid age range
Invalid distance
Invalid values
Unauthorized access
Duplicate preference record
```

------------------------------------------------------------------------

# Prompt 05 --- Dating Preferences Mobile UI

## Goal

Create a polished preferences screen.

## UX

Provide controls for:

``` text
Who do you want to meet?
Age range
Distance
Dating intention
Lifestyle preferences
Interests
```

Use appropriate mobile controls:

``` text
Range selector
Checkboxes
Chips
Dropdown/select controls
Toggles
```

Do not make every preference mandatory.

Clearly distinguish:

``` text
Profile information
```

from:

``` text
Discovery preferences
```

## Requirements

Persist preferences through the backend.

Handle:

``` text
Loading
Saving
Validation
Network errors
Unauthenticated state
```

## Testing

Verify the entire mobile → API → repository flow.

------------------------------------------------------------------------

# Prompt 06 --- Discovery Backend

## Goal

Build the backend that returns profiles the authenticated user can
discover.

## Requirements

Discovery must use:

``` text
User profile
+
Dating preferences
```

At minimum consider:

``` text
Age
Gender preference
City/distance where supported by current data
Dating intention where available
```

Exclude:

``` text
Current user
Blocked users if blocking exists
Already processed profiles according to the current product rules
Invalid/incomplete records where appropriate
```

Do not build an advanced ML recommendation system yet.

Start with a deterministic, explainable filtering layer.

## Architecture

Use:

``` text
Discovery API
    ↓
Discovery service
    ↓
Profile repository
Preference repository
Like repository
```

Keep business logic out of the route.

## Important

Do not claim geographical distance calculations unless the current data
model actually supports coordinates.

If only city is available, use city-based filtering and document the
limitation.

## Tests

Test:

``` text
Correct user excluded
Gender filtering
Age filtering
Preference filtering
Already processed profiles
Empty result
Unauthorized access
Malformed data
```

------------------------------------------------------------------------

# Prompt 07 --- Discovery Mobile Experience

## Goal

Create the main dating discovery experience.

## UI

Build a polished profile-card experience containing:

``` text
Photo
Name
Age
City
Occupation
Bio
Interests
Selected prompts
Verification state when available
```

Actions:

``` text
Pass
Like
```

The experience should be visually engaging and smooth.

Do not implement Super Like yet.

Do not implement paid features yet.

## Requirements

Handle:

``` text
Loading
Empty discovery state
Network failure
Profile pagination/batching if supported
Like
Pass
```

Avoid loading the entire user database into the mobile application.

## Empty state

Provide a useful state such as:

``` text
You've reached the end for now.
Try changing your preferences or check back later.
```

Do not fabricate profiles.

------------------------------------------------------------------------

# Prompt 08 --- Like / Pass Backend

## Goal

Implement the core interaction system.

## Requirements

Support:

``` text
Like
Pass
```

Store:

``` text
actor_user_id
target_user_id
action
created_at
```

Use the existing likes repository/data model where possible.

## Rules

A user:

``` text
cannot like themselves
cannot pass themselves
cannot create duplicate active actions
```

Repeated requests must be handled predictably.

The backend must determine the authenticated actor.

Never accept the actor identity blindly from the client.

## Match detection

When:

``` text
A likes B
```

check whether:

``` text
B already likes A
```

If yes:

``` text
create match
```

Do not build the full match UI in this prompt.

## Tests

Test:

``` text
Like
Pass
Self-like rejection
Self-pass rejection
Duplicate action
Mutual like
No mutual like
Unauthorized access
Match duplication prevention
```

------------------------------------------------------------------------

# Prompt 09 --- Match System

## Goal

Build the match domain and APIs cleanly.

## Requirements

A match exists only when both users have liked each other.

Store appropriate data such as:

``` text
match_id
user_a
user_b
created_at
status
```

Use a canonical user ordering where useful so the same pair cannot
create duplicate matches.

Support:

``` text
List my matches
Get a match
```

Do not expose unrelated users' matches.

## Future compatibility

Design the match model so it can later support:

``` text
active
unmatched
blocked
```

without unnecessary redesign.

## Tests

Test:

``` text
Mutual like creates one match
Repeated mutual like does not duplicate
Non-mutual like does not create match
Only matched users can access the match
Unauthorized access
Invalid match ID
```

------------------------------------------------------------------------

# Prompt 10 --- Match Mobile UI

## Goal

Create a polished Matches experience.

## Requirements

Add:

``` text
Matches screen
Match cards
Profile preview
Match date/time
Start conversation action
```

When a new match is created, provide a clear match confirmation.

Example concept:

``` text
It's a Match! 💕

You and [Name] liked each other.

[Send a message]
[Keep discovering]
```

Do not implement full real-time chat in this prompt.

## UX

Handle:

``` text
Loading
No matches
Network error
Stale match
```

------------------------------------------------------------------------

# Prompt 11 --- Chat Backend

## Goal

Implement one-to-one messaging between matched users.

## Requirements

Use the existing `messages.csv` repository/data model where possible.

A message should contain appropriate fields such as:

``` text
message_id
match_id
sender_id
receiver_id
message
created_at
status
```

## Rules

Only users who belong to the match can send/read messages.

Reject:

``` text
Messages to non-matches
Messages using another user's sender ID
Invalid match IDs
Empty messages
Excessively large messages
```

The backend must derive the sender from authentication.

## APIs

Implement appropriate endpoints for:

``` text
Send message
Get conversation
```

Follow existing API conventions.

## Important

This prompt does NOT require WebSockets.

Start with reliable REST-based messaging.

Design the service so real-time delivery can be added later.

## Tests

Test:

``` text
Matched user sends message
Matched user reads messages
Non-match cannot send
Non-match cannot read
Unauthorized access
Empty message
Message length validation
Sender spoofing prevention
```

------------------------------------------------------------------------

# Prompt 12 --- Chat Mobile UI

## Goal

Create the first usable chat experience.

## Requirements

Build:

``` text
Chat list
Conversation screen
Message bubbles
Timestamp
Text input
Send button
Loading state
Error state
```

Show:

``` text
Match/profile name
Profile image when available
Latest message
```

Conversation should visually distinguish:

``` text
My message
Other person's message
```

## Important

Do not implement WebSockets yet.

Use the REST APIs created in Prompt 11.

Do not introduce a third-party chat SDK yet.

## Future-ready design

Keep the UI/service layer structured so polling or WebSockets can later
replace the transport without rewriting the entire screen.

------------------------------------------------------------------------

# Prompt 13 --- Daily Like Limit / Usage Entitlements

## Goal

Introduce the free-user daily Like limit.

Initial product rule:

``` text
Free user:
10 Likes per day
```

The limit must be enforced by the backend.

## Important

Never rely only on the mobile UI.

The backend must reject an 11th Like for a free user.

Create a reusable entitlement/usage concept rather than hardcoding `10`
throughout the code.

Example conceptual model:

``` text
Feature:
LIKE

Daily limit:
10

Usage:
current count
reset date
```

The exact implementation should fit the current CSV architecture.

## Requirements

Support:

``` text
Daily counter
Automatic daily reset
Backend enforcement
Remaining likes
Clear error response
```

Do not implement payment yet.

Do not implement unlimited access yet except through a clean entitlement
abstraction that can later support subscriptions.

## Tests

Test:

``` text
1st like
10th like
11th like
Daily reset
Duplicate action behavior
Unauthorized request
Different users have independent limits
```

------------------------------------------------------------------------

# Prompt 14 --- Premium Entitlement Foundation

## Goal

Create the subscription/entitlement domain without integrating payment
yet.

## Requirements

Design a model capable of representing:

``` text
Free
Premium
```

and feature entitlements such as:

``` text
daily_likes
super_likes
who_liked_me
advanced_filters
rewind
```

Do not assume every premium feature exists yet.

The important goal is to separate:

``` text
Subscription state
```

from:

``` text
Feature enforcement
```

Conceptually:

``` text
User
 ↓
Subscription
 ↓
Entitlements
 ↓
Feature access
```

The Like limit from Prompt 13 should be able to use this entitlement
system.

## Important

Do not connect a payment provider yet.

Do not pretend a user is premium based on a mobile-only flag.

Premium state must be server-controlled.

## Tests

Test:

``` text
Free entitlement
Premium entitlement
Expired subscription
Unknown entitlement
Feature access
Unauthorized manipulation attempt
```

------------------------------------------------------------------------

# Prompt 15 --- Super Like

## Goal

Implement Super Like as a separate interaction from normal Like.

## Initial product concept

Free:

``` text
1 Super Like per day
```

Premium:

``` text
More Super Likes according to entitlement
```

Do not hardcode premium quantities inside multiple modules.

## Requirements

Store Super Like distinctly from Like.

A Super Like should:

``` text
Be visible to the recipient
Count against the sender's allowance
Participate in mutual matching rules appropriately
Not create duplicate interactions
```

Define clearly whether:

``` text
Super Like also implies Like
```

and keep the behavior consistent throughout backend and UI.

## Tests

Test:

``` text
Super Like
Daily limit
Premium allowance
Duplicate Super Like
Self Super Like
Unauthorized access
Mutual interaction
```

------------------------------------------------------------------------

# Prompt 16 --- Who Liked You

## Goal

Build the "Who Liked You" feature.

## Free users

Show an appropriate limited/teaser experience without leaking private
information that should be premium-only.

## Premium users

Allow users to see people who have liked them.

## Requirements

Backend must enforce access.

Do not trust:

``` text
is_premium=true
```

from the mobile client.

Use the entitlement system from Prompt 14.

Support:

``` text
List people who liked me
Pagination/batching
Respect blocked/unmatched states when applicable
```

## Tests

Test:

``` text
Free access
Premium access
Expired subscription
No likes
Multiple likes
Unauthorized access
```

------------------------------------------------------------------------

# Prompt 17 --- Rewind

## Goal

Allow an entitled user to undo their most recent Pass.

## Requirements

Track enough interaction information to identify the last eligible Pass.

Rules should define:

``` text
Which Pass can be rewound?
How many Rewinds are available?
What happens after a Like?
What happens after a Match?
```

Keep the first implementation simple.

Premium entitlement should control access.

## Tests

Test:

``` text
Valid rewind
No previous pass
Multiple passes
Unauthorized access
Free user
Premium user
Expired entitlement
```

------------------------------------------------------------------------

# Prompt 18 --- Advanced Discovery Filters

## Goal

Add additional discovery filters for users with the appropriate
entitlement.

Potential filters:

``` text
Education
Occupation
Interests
Lifestyle
Dating intention
Languages
Height
```

Only expose filters that are supported by the current profile model.

## Important

Do not turn discovery into a giant complex query.

Keep the filtering service modular:

``` text
Base eligibility
+
Preference filters
+
Optional advanced filters
```

The same discovery rules must be enforced on the backend.

## Tests

Test combinations of filters and ensure users cannot bypass premium
restrictions by calling the API directly.

------------------------------------------------------------------------

# Prompt 19 --- Notifications Foundation

## Goal

Create a notification domain for important dating events.

Initial events:

``` text
New Like
Super Like
New Match
New Message
```

Start with an in-app notification model.

Do not implement external push infrastructure in this prompt.

## Requirements

Support:

``` text
Create notification
List notifications
Mark as read
Unread count
```

Only the notification owner can access their notifications.

## Tests

Test:

``` text
Notification creation
List
Read
Unread count
Ownership
Duplicate handling where appropriate
```

------------------------------------------------------------------------

# Prompt 20 --- Safety: Block / Report / Unmatch

## Goal

Implement the core trust and safety controls.

## Block

A blocked user should not appear in relevant discovery/matching/chat
experiences according to defined rules.

## Report

Support structured reasons:

``` text
Spam
Fake profile
Harassment
Inappropriate content
Scam
Other
```

Do not expose unnecessary reporter information to the reported user.

## Unmatch

Allow either matched user to end the match.

After unmatch:

``` text
Existing conversation behavior must be defined consistently.
```

Do not silently delete data without a clear rule.

## Security

All actions must be authenticated.

## Tests

Cover:

``` text
Block
Report
Unmatch
Unauthorized requests
Duplicate reports
Blocked discovery
Blocked chat
Unmatched conversation access
```

------------------------------------------------------------------------

# Prompt 21 --- Profile Verification Foundation

## Goal

Prepare the product for verified profiles.

Do not implement complex identity verification in this prompt.

Create a verification state that can support future verification
workflows.

Possible states:

``` text
unverified
pending
verified
rejected
```

Do not allow clients to set themselves to `verified`.

Verification status must be server-controlled.

## UI

Display a verification badge only when the backend says the profile is
verified.

------------------------------------------------------------------------

# Prompt 22 --- AI Profile Assistant

## Goal

Add the first meaningful AI feature.

The AI should help users improve their dating profile.

Possible functions:

``` text
Generate bio
Improve bio
Suggest profile prompts
Suggest interests based on user-written text
Suggest conversation-friendly profile content
```

## Important

AI output must be:

``` text
Optional
Editable
User-approved
```

Never automatically overwrite a user's profile.

Do not send sensitive private information unnecessarily to an LLM.

Keep the AI service isolated behind a backend service interface so the
provider can change later.

## Tests

Test:

``` text
Valid generation
Empty input
Long input
AI failure
Timeout
Invalid AI output
User approval flow
```

------------------------------------------------------------------------

# Prompt 23 --- AI Icebreakers / Message Suggestions

## Goal

Help users start conversations after matching.

Example:

``` text
Match profile:
Likes trekking
Works in technology
Loves coffee
```

AI suggestions:

``` text
"What's the best trek you've done so far?"

"You mentioned coffee — what's your go-to order?"

"Tech + trekking is an interesting combination. Which do you enjoy more?"
```

## Rules

AI suggestions should be based only on information that the user is
allowed to see.

Do not automatically send AI-generated messages.

The user must choose/edit/send.

## Tests

Test:

``` text
Valid match
No match
Missing profile information
AI failure
Unsafe/invalid output
```

------------------------------------------------------------------------

# Prompt 24 --- Compatibility Engine V1

## Goal

Build a transparent deterministic compatibility score before attempting
ML.

Possible signals:

``` text
Dating intention
Age preference compatibility
Interests
Lifestyle
Distance/location where supported
Languages
Profile preferences
```

Do not create a fake scientific claim.

The score should be described as:

``` text
Compatibility estimate
```

not a prediction of relationship success.

## Output

Provide:

``` text
Compatibility percentage
Top matching factors
```

Example:

``` text
82% compatibility

Why:
• Both prefer long-term relationships
• 4 shared interests
• Both prefer similar lifestyle choices
```

## Important

The score must be explainable and testable.

Do not use an ML model yet.

------------------------------------------------------------------------

# Prompt 25 --- Smart Discovery V1

## Goal

Improve discovery ordering using the deterministic compatibility signals
from Prompt 24.

Do not build a machine-learning recommender yet.

Use a transparent ranking approach such as:

``` text
Eligibility
    ↓
Preference compatibility
    ↓
Profile completeness
    ↓
Shared interests
    ↓
Compatibility
    ↓
Recent activity where supported
```

Avoid creating a popularity ranking that unfairly hides new users.

Document the ranking logic.

## Tests

Test:

``` text
Correct eligibility
Stable ranking
New users are not permanently buried
Preference matching
Compatibility ordering
Blocked users
Already processed users
```

------------------------------------------------------------------------

# Prompt 26 --- Profile Completion & Quality System

## Goal

Help users create stronger profiles.

Create a profile-completeness calculation based on meaningful fields.

Example:

``` text
Profile completeness: 85%

✓ Basic information
✓ Bio
✓ Interests
✓ Dating intention
✓ Photos
○ Prompts
○ Lifestyle
```

Do not score users based on attractiveness.

The score should measure:

``` text
Profile completeness
Profile information quality
```

not desirability.

## UI

Show actionable suggestions:

``` text
Add another photo
Add 3 interests
Answer a profile prompt
Add your dating intention
```

------------------------------------------------------------------------

# Prompt 27 --- Media / Multiple Profile Photos Foundation

## Goal

Move beyond the single `profile_image_url` model.

Prepare support for:

``` text
Multiple photos
Primary photo
Photo ordering
Delete photo
Set primary photo
```

## Important

If actual cloud image storage is not yet available, implement the
domain/API abstraction without introducing unsafe local production
storage.

Do not expose private file paths.

Keep storage behind a service/repository abstraction so a future cloud
storage provider can be added cleanly.

------------------------------------------------------------------------

# Prompt 28 --- Subscription UI

## Goal

Build the premium subscription experience using the entitlement model.

Show:

``` text
Free plan
Premium plan
Feature comparison
Current subscription status
```

Potential premium benefits:

``` text
Unlimited Likes
More Super Likes
Who Liked You
Rewind
Advanced Filters
Future Boost
```

Do not claim payment success based on a mobile-only action.

The UI should clearly show:

``` text
Current plan
Available benefits
Subscription status
```

Payment provider integration comes in the next prompt.

------------------------------------------------------------------------

# Prompt 29 --- Payment Integration

## Goal

Integrate real subscription payment only after the
subscription/entitlement architecture is working.

## Important

Before coding:

1.  Inspect the current project.
2.  Confirm the entitlement model.
3.  Confirm subscription states.
4.  Confirm the target deployment environment.
5.  Select the appropriate payment provider for the target market and
    platform.
6.  Read the provider's current documentation.
7.  Keep payment secrets on the backend only.

Do not hardcode secret keys.

Do not trust payment success reported directly by the client.

## Required flow

Conceptually:

``` text
Mobile
  ↓
Backend
  ↓
Payment provider
  ↓
Payment verification/webhook
  ↓
Subscription state
  ↓
Entitlements
  ↓
Premium features
```

The backend must verify payment status.

## Handle

``` text
Successful payment
Failed payment
Cancelled payment
Expired subscription
Duplicate webhook
Repeated payment notification
Invalid signature
```

## Important

Use the payment provider's current official integration requirements at
implementation time.

Do not invent API fields or webhook behavior.

------------------------------------------------------------------------

# Prompt 30 --- End-to-End Phase 2 Integration Test

## Goal

After the major Phase 2 features are implemented, perform a complete
regression and integration test.

## Test flow

Create at least two test users:

``` text
User A
User B
```

Run:

``` text
Register A
Register B
        ↓
Login A
Login B
        ↓
Create profiles
        ↓
Set preferences
        ↓
Discovery
        ↓
A likes B
        ↓
B likes A
        ↓
Match created
        ↓
Open chat
        ↓
Send messages
        ↓
Notification created
```

Also test:

``` text
Daily Like limit
Super Like
Premium entitlement
Who Liked You
Rewind
Advanced filters
Block
Report
Unmatch
```

## Security regression

Verify:

``` text
User A cannot access User B's private resources.
Client cannot impersonate another user.
Free users cannot bypass premium restrictions.
Blocked users are handled correctly.
Non-matched users cannot chat.
Payment/subscription state cannot be forged by the client.
```

## Final verification

Run:

``` bash
pytest -v
```

Start the backend and verify:

``` text
/health
/docs
```

Verify the mobile application.

Record:

``` text
Total tests
Passed
Failed
Skipped
Warnings
Known limitations
```

Do not hide failures.

------------------------------------------------------------------------

# Prompt 31 --- Phase 2 Architecture / Documentation Update

## Goal

Document the completed Phase 2 implementation.

Update documentation to accurately reflect:

``` text
Current architecture
Implemented features
API endpoints
Repository/data model
Mobile screens
Authentication
Discovery
Likes
Matches
Chat
Entitlements
Premium
Safety
AI
```

Clearly distinguish:

``` text
Implemented
In progress
Future
```

Do not document a feature as complete if it is only partially
implemented.

## Important

Continue to state that CSV is the temporary development persistence
layer.

Do not claim Supabase is the production database.

------------------------------------------------------------------------

# Prompt 32 --- Phase 2 Final Audit

## Goal

Perform a final audit before moving to production-oriented work.

Inspect:

``` text
Backend
Mobile
Tests
Environment configuration
CSV repositories
API security
Authentication
Authorization
Premium enforcement
Chat authorization
Safety controls
AI integration
Documentation
```

Look for:

``` text
Security vulnerabilities
Ownership bugs
Data leakage
Inconsistent API behavior
Duplicate business logic
Missing tests
Broken mobile states
Secrets in source code
Client-side-only entitlement enforcement
```

Fix only genuine issues discovered during the audit.

Do not perform the Supabase migration in this task.

## Final report

Provide:

``` text
A. Features completed

B. Tests
Before:
After:
Passed:
Failed:
Skipped:

C. Bugs found and fixed

D. Files changed

E. Known limitations

F. Current architecture

G. Recommended next phase
```

------------------------------------------------------------------------

# Phase 2 Completion Criteria

Phase 2 should be considered complete only when the core dating
experience works end-to-end:

``` text
Register
   ↓
Login
   ↓
Strong Profile
   ↓
Dating Preferences
   ↓
Discovery
   ↓
Like / Pass
   ↓
Mutual Like
   ↓
Match
   ↓
Chat
```

And the monetization/safety foundation exists:

``` text
Daily Like Limit
Premium Entitlements
Super Like
Who Liked You
Rewind
Advanced Filters
Notifications
Block
Report
Unmatch
```

And the product has initial intelligent features:

``` text
AI Profile Assistant
AI Icebreakers
Compatibility V1
Smart Discovery V1
Profile Completion
```

And:

``` text
Tests pass
No obvious authorization bypass exists
No secrets are exposed
Mobile/backend communication works
Documentation matches reality
CSV remains the current development repository
```

------------------------------------------------------------------------

# What NOT to Do During Phase 2

Do not:

``` text
Migrate to Supabase
Replace the repository architecture
Introduce microservices
Introduce Kubernetes
Rewrite working authentication
Remove JWT without a dedicated migration task
Trust client-side premium flags
Expose payment secrets
Allow client-side user impersonation
Build ML recommendations before deterministic compatibility works
Automatically send AI-generated messages
Automatically overwrite user profiles with AI output
Claim compatibility scores predict relationship success
Delete tests to make the suite green
```

------------------------------------------------------------------------

# Recommended Execution Order

Use this exact sequence unless a real implementation dependency requires
a small adjustment:

``` text
01  Strong Profile Backend
02  Strong Profile Mobile UI
03  Profile Prompts & Interests
04  Dating Preferences Backend
05  Dating Preferences Mobile UI
06  Discovery Backend
07  Discovery Mobile
08  Like / Pass Backend
09  Match System
10  Match Mobile UI
11  Chat Backend
12  Chat Mobile UI
13  Daily Like Limit
14  Premium Entitlement Foundation
15  Super Like
16  Who Liked You
17  Rewind
18  Advanced Discovery Filters
19  Notifications
20  Block / Report / Unmatch
21  Profile Verification Foundation
22  AI Profile Assistant
23  AI Icebreakers
24  Compatibility V1
25  Smart Discovery V1
26  Profile Completion
27  Multiple Photos Foundation
28  Subscription UI
29  Payment Integration
30  End-to-End Integration Test
31  Documentation Update
32  Final Phase 2 Audit
```

------------------------------------------------------------------------

# Development Principle

The goal is not to copy every feature from existing dating apps.

The goal is to build a product where:

``` text
Profile quality
      +
Preference quality
      +
Relevant discovery
      +
Meaningful matching
      +
Easy conversation
      +
Trust & safety
      +
Useful AI
      +
Fair monetization
```

work together as one coherent experience.

Build the foundation first, then intelligence, then monetization, then
scale.

Supabase migration and production-scale infrastructure remain separate
future work.
